package com.phishsense.mobile

import android.Manifest
import android.app.Application
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.NavigationBarItemDefaults
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import androidx.core.view.WindowCompat
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import com.phishsense.mobile.data.local.ScanEntity
import com.phishsense.mobile.network.BackendHealth
import com.phishsense.mobile.network.BackendEndpoint
import com.phishsense.mobile.network.BrowserForensicsRepository
import com.phishsense.mobile.network.BrowserForensicsResult
import com.phishsense.mobile.qr.QrDecoder
import com.phishsense.mobile.qr.QrDecodeResult
import com.phishsense.mobile.qr.QrPhotoCapture
import com.phishsense.mobile.ui.screens.BrowserForensicsScreen
import com.phishsense.mobile.ui.screens.QrInspectorScreen
import com.phishsense.mobile.manual.ManualScanPolicy
import com.phishsense.mobile.message.model.IncomingMessage
import com.phishsense.mobile.sharing.SharedTextPolicy
import com.phishsense.mobile.inspection.LinkInspector
import com.phishsense.mobile.warning.WarningNotifier
import com.phishsense.mobile.worker.DeepScanWorker
import com.phishsense.mobile.ui.screens.LinkXRayScreen
import com.phishsense.mobile.ui.screens.SafetyPulseScreen
import com.phishsense.mobile.ui.screens.HomeScreen
import com.phishsense.mobile.ui.screens.HistoryScreen
import com.phishsense.mobile.ui.screens.ResultScreen
import com.phishsense.mobile.ui.screens.SettingsScreen
import com.phishsense.mobile.ui.screens.ThreatIntelligenceScreen
import com.phishsense.mobile.ui.theme.CyberBackground
import com.phishsense.mobile.ui.theme.CyberMuted
import com.phishsense.mobile.ui.theme.CyberPrimary
import com.phishsense.mobile.ui.theme.PhishSenseTheme
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import kotlinx.coroutines.Job
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import kotlinx.coroutines.NonCancellable
import java.util.UUID
import java.io.IOException
import androidx.work.await
import com.phishsense.mobile.evidence.ScreenshotStore

class MainActivity : ComponentActivity() {
    private lateinit var viewModel: PhishSenseViewModel
    private var warningScanId by mutableStateOf<String?>(null)
    private var incomingSharedText by mutableStateOf<String?>(null)
    private var shareEventId by mutableStateOf(0L)
    private var imageEventId by mutableStateOf(0L)
    private val notificationPermissionLauncher = registerForActivityResult(ActivityResultContracts.RequestPermission()) {
        viewModel.refreshNotificationAccess(this)
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        viewModel = ViewModelProvider(this)[PhishSenseViewModel::class.java]
        warningScanId = intent.getStringExtra(WARNING_SCAN_ID)
        receiveSharedText(intent)
        receiveSharedImage(intent)
        setContent {
            val lightMode = viewModel.lightModeEnabled
            PhishSenseTheme(lightMode) {
                val backgroundColor = CyberBackground.toArgb()
                SideEffect { applySystemBarAppearance(lightMode, backgroundColor) }
                PhishSenseApp(viewModel, warningScanId, incomingSharedText, shareEventId, imageEventId)
            }
        }
        val settings = (application as PhishSenseApplication).protectionSettings
        val granted = Build.VERSION.SDK_INT < 33 ||
            ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED
        if (NotificationPermissionPolicy.shouldRequest(Build.VERSION.SDK_INT, granted, settings.notificationPermissionRequested)) {
            settings.notificationPermissionRequested = true
            notificationPermissionLauncher.launch(Manifest.permission.POST_NOTIFICATIONS)
        }
    }

    @Suppress("DEPRECATION")
    private fun applySystemBarAppearance(lightMode: Boolean, backgroundColor: Int) {
        WindowCompat.getInsetsController(window, window.decorView).apply {
            isAppearanceLightStatusBars = lightMode
            isAppearanceLightNavigationBars = lightMode
        }
        if (Build.VERSION.SDK_INT < 35) {
            window.statusBarColor = backgroundColor
            window.navigationBarColor = backgroundColor
        }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        warningScanId = intent.getStringExtra(WARNING_SCAN_ID)
        receiveSharedText(intent)
        receiveSharedImage(intent)
    }

    private fun receiveSharedImage(intent: Intent) {
        if (intent.action != Intent.ACTION_SEND || intent.type?.startsWith("image/") != true) return
        val uri = runCatching {
            if (Build.VERSION.SDK_INT >= 33) intent.getParcelableExtra(Intent.EXTRA_STREAM, Uri::class.java)
            else @Suppress("DEPRECATION") (intent.getParcelableExtra(Intent.EXTRA_STREAM) as? Uri)
        }.getOrNull() ?: return
        if (uri.scheme != "content") return
        viewModel.decodeQr(uri)
        imageEventId += 1
        intent.removeExtra(Intent.EXTRA_STREAM)
    }

    private fun receiveSharedText(intent: Intent) {
        val text = runCatching {
            val extra = if (intent.action == Intent.ACTION_PROCESS_TEXT) Intent.EXTRA_PROCESS_TEXT else Intent.EXTRA_TEXT
            SharedTextPolicy.receive(intent.action, intent.type, intent.getCharSequenceExtra(extra))
        }.getOrNull() ?: return
        incomingSharedText = text
        shareEventId += 1
        // Do not reconsume the same share after Activity recreation, or retain its
        // original body inside the launch intent once the editable draft exists.
        intent.removeExtra(Intent.EXTRA_TEXT)
        intent.removeExtra(Intent.EXTRA_PROCESS_TEXT)
    }

    override fun onResume() {
        super.onResume()
        if (::viewModel.isInitialized) viewModel.refreshNotificationAccess(this)
    }
}

class PhishSenseViewModel(application: Application) : AndroidViewModel(application) {
    private val app = application as PhishSenseApplication
    val scans: StateFlow<List<ScanEntity>> = app.scanRepository.observeAll()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyList())

    var liveProtectionEnabled by mutableStateOf(app.protectionSettings.liveProtectionEnabled)
        private set

    var lightModeEnabled by mutableStateOf(app.protectionSettings.lightModeEnabled)
        private set

    fun updateLightMode(enabled: Boolean) {
        app.protectionSettings.lightModeEnabled = enabled
        lightModeEnabled = enabled
    }
    var notificationAccessEnabled by mutableStateOf(false)
        private set
    var notificationPostingEnabled by mutableStateOf(false)
        private set
    var backendHealth by mutableStateOf<BackendHealth?>(null)
        private set
    var checkingBackend by mutableStateOf(false)
        private set
    var backendAddress by mutableStateOf(app.protectionSettings.backendBaseUrl)
        private set
    var backendAddressError by mutableStateOf<String?>(null)
        private set
    var backendAccessKey by mutableStateOf(app.protectionSettings.backendAccessKey)
        private set
    private var healthJob: Job? = null
    var capturingScreenshotFor by mutableStateOf<String?>(null)
        private set
    var screenshotRevision by mutableIntStateOf(0)
        private set
    var screenshotErrors by mutableStateOf<Map<String,String>>(emptyMap())
        private set

    private val forensicsRepository = BrowserForensicsRepository(
        { app.protectionSettings.backendBaseUrl }, { app.protectionSettings.backendAccessKey })
    var forensicsUrl by mutableStateOf("")
        private set
    var forensicsResult by mutableStateOf<BrowserForensicsResult?>(null)
        private set
    var inspectingBrowser by mutableStateOf(false)
        private set
    fun updateForensicsUrl(value: String) {
        if (inspectingBrowser) return
        forensicsUrl = value
        forensicsResult = null
    }
    fun inspectBrowser() {
        if (inspectingBrowser || forensicsUrl.isBlank()) return
        val input = forensicsUrl.trim()
        inspectingBrowser = true
        forensicsResult = null
        viewModelScope.launch {
            try { forensicsResult = forensicsRepository.inspect(input) }
            finally { inspectingBrowser = false }
        }
    }
    var qrResult by mutableStateOf<QrDecodeResult?>(null)
        private set
    var readingQr by mutableStateOf(false)
        private set
    private var qrJob: Job? = null
    private var qrGeneration = 0L
    fun decodeQr(uri: Uri, isCameraCapture: Boolean = false) {
        qrJob?.cancel()
        val generation = ++qrGeneration
        readingQr = true
        qrResult = null
        qrJob = viewModelScope.launch {
            try {
                qrResult = QrDecoder.decode(app, uri)
            } finally {
                if (generation == qrGeneration) readingQr = false
                if (isCameraCapture) QrPhotoCapture.discard(app, uri)
            }
        }
    }

    fun captureScreenshot(scanId: String) {
        if(capturingScreenshotFor!=null) return
        capturingScreenshotFor=scanId
        screenshotErrors=screenshotErrors-scanId
        viewModelScope.launch {
            try {
                val scan=app.scanRepository.findById(scanId) ?: return@launch
                ManualScanPolicy.validate(scan.url)?.let { throw IllegalArgumentException(it) }
                val response=app.backendRepository.captureScreenshot(scan.url)
                if(response.status!="COMPLETE") throw IOException(response.detail ?: "Browser capture unavailable")
                val saved=withContext(Dispatchers.IO) { ScreenshotStore.save(app,scanId,response.screenshotBase64) }
                if(!saved) throw IOException("Capture was missing, invalid or exceeded the image limit")
                screenshotRevision+=1
            } catch(error: Exception) {
                if(error is CancellationException) throw error
                screenshotErrors=screenshotErrors+(scanId to "Page capture could not complete. Check the backend connection or try another page.")
            } finally { capturingScreenshotFor=null }
        }
    }
    var requestingDeepScanIds by mutableStateOf(emptySet<String>())
        private set
    var manualReviewErrors by mutableStateOf(emptyMap<String, String>())
        private set

    fun requestDeepScan(scanId: String) {
        if (scanId in requestingDeepScanIds) return
        requestingDeepScanIds = requestingDeepScanIds + scanId
        manualReviewErrors = manualReviewErrors - scanId
        viewModelScope.launch {
            try {
                val scan = app.scanRepository.findById(scanId) ?: return@launch
                val validationError = ManualScanPolicy.validate(scan.url)
                if (validationError != null) {
                    manualReviewErrors = manualReviewErrors + (scanId to validationError)
                    return@launch
                }

                withContext(NonCancellable) {
                    if (app.scanRepository.queueManualDeepScan(scanId)) enqueueDeepScan(scanId)
                }
            } catch (exception: Exception) {
                if (exception is CancellationException) throw exception
                manualReviewErrors = manualReviewErrors + (scanId to "Deep analysis could not be requested. Try again.")
            } finally {
                requestingDeepScanIds = requestingDeepScanIds - scanId
            }
        }
    }

    private suspend fun enqueueDeepScan(scanId: String) {
        try {
            DeepScanWorker.enqueue(app, scanId).await()
        } catch (exception: Exception) {
            if (exception is CancellationException) throw exception
            app.scanRepository.markQueueFailed(scanId)
        }
    }

    var savingManualScan by mutableStateOf(false)
        private set
    var manualScanError by mutableStateOf<String?>(null)
        private set
    var manualScanToOpen by mutableStateOf<String?>(null)
        private set

    fun clearManualScanError() { manualScanError = null }
    fun consumeManualScanNavigation() { manualScanToOpen = null }

    suspend fun inspectUrl(text: String) = withContext(Dispatchers.Default) {
        LinkInspector.inspect(text, app.urlRiskEngine)
    }

    fun saveInspectedUrl(url: String) {
        if (savingManualScan || manualScanToOpen != null) return
        ManualScanPolicy.validate(url)?.let { manualScanError = it; return }
        savingManualScan = true
        manualScanError = null
        viewModelScope.launch {
            try {
                val local = withContext(Dispatchers.Default) { app.urlRiskEngine.analyze(url) }
                val message = IncomingMessage(UUID.randomUUID().toString(), app.packageName, null, "",
                    System.currentTimeMillis(), listOf(url))
                val scan = app.scanRepository.create(message, local)
                if (ManualScanPolicy.needsDeepScan(local.riskLevel)) {
                    enqueueDeepScan(scan.scanId)
                    runCatching { WarningNotifier.showLocalWarning(app, scan.scanId, local) }
                }
                manualScanToOpen = scan.scanId
            } catch (exception: Exception) {
                if (exception is CancellationException) throw exception
                manualScanError = "The scan could not be saved (${exception.javaClass.simpleName}). Try again."
            } finally {
                savingManualScan = false
            }
        }
    }
    fun saveBackendAddress(value: String, accessKey: String) {
        val normalized = BackendEndpoint.normalize(value, BuildConfig.DEBUG)
        if (normalized == null) {
            backendAddressError = if (BuildConfig.DEBUG)
                "Use an HTTPS server address or a local Wi-Fi address such as http://192.168.1.10:8766/ with no path."
                else "Use an HTTPS server address with no path, password, or query."
            return
        }
        healthJob?.cancel()
        checkingBackend = false
        backendHealth = null
        app.protectionSettings.backendBaseUrl = normalized
        app.protectionSettings.backendAccessKey = accessKey.trim()
        backendAddress = normalized
        backendAccessKey = accessKey.trim()
        backendAddressError = null
        refreshBackendHealth()
    }

    fun updateLiveProtectionEnabled(enabled: Boolean) {
        app.protectionSettings.liveProtectionEnabled = enabled
        liveProtectionEnabled = enabled
    }

    fun refreshNotificationAccess(context: android.content.Context) {
        notificationAccessEnabled = NotificationManagerCompat.getEnabledListenerPackages(context).contains(context.packageName)
        notificationPostingEnabled = NotificationManagerCompat.from(context).areNotificationsEnabled()
    }

    fun refreshBackendHealth() {
        if (checkingBackend) return
        checkingBackend = true
        healthJob = viewModelScope.launch {
            backendHealth = runCatching { app.backendRepository.checkHealth() }
                .getOrElse { BackendHealth(false, it.javaClass.simpleName) }
            checkingBackend = false
        }
    }

    fun scan(scanId: String): StateFlow<ScanEntity?> = app.scanRepository.observeById(scanId)
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), null)
}

private data class MainDestination(val route: String, val label: String, val glyph: String)

private val mainDestinations = listOf(
    MainDestination("dashboard", "Home", "⌂"),
    MainDestination("history", "History", "◷"),
    MainDestination("threats", "Threats", "⚑"),
    MainDestination("settings", "Settings", "⚙")
)

@Composable
fun PhishSenseApp(vm: PhishSenseViewModel, initialScanId: String? = null, sharedText: String? = null, shareEventId: Long = 0, imageEventId: Long = 0) {
    val nav = rememberNavController()
    val scans by vm.scans.collectAsStateWithLifecycle()
    val currentEntry by nav.currentBackStackEntryAsState()
    val route = currentEntry?.destination?.route ?: "dashboard"
    val showBottomBar = route in mainDestinations.map { it.route }
    var inspectionInitialText by rememberSaveable { mutableStateOf("") }
    var inspectionSession by rememberSaveable { mutableIntStateOf(0) }
    val openInspector: (String) -> Unit = { text ->
        inspectionInitialText = text
        inspectionSession += 1
        vm.clearManualScanError()
        nav.navigate("inspect") { launchSingleTop = true }
    }

    LaunchedEffect(initialScanId) {
        initialScanId?.let { nav.navigate("result/$it") { launchSingleTop = true } }
    }
    LaunchedEffect(shareEventId) {
        if (shareEventId > 0 && sharedText != null) openInspector(sharedText)
    }
    LaunchedEffect(imageEventId) {
        if (imageEventId > 0) nav.navigate("qr-inspector") { launchSingleTop = true }
    }
    LaunchedEffect(vm.manualScanToOpen) {
        vm.manualScanToOpen?.let {
            nav.navigate("result/$it") { launchSingleTop = true }
            vm.consumeManualScanNavigation()
        }
    }

    Scaffold(
        containerColor = CyberBackground,
        bottomBar = {
            if (showBottomBar) {
                NavigationBar(containerColor = CyberBackground, tonalElevation = 0.dp) {
                    mainDestinations.forEach { destination ->
                        val selected = route == destination.route
                        NavigationBarItem(
                            selected = selected,
                            onClick = {
                                nav.navigate(destination.route) {
                                    popUpTo(nav.graph.findStartDestination().id) { saveState = true }
                                    launchSingleTop = true
                                    // Restoring Home can reopen the saved tab stack above it.
                                    // Always show the dashboard when the Home tab is selected.
                                    restoreState = destination.route != "dashboard"
                                }
                            },
                            icon = {
                                Text(
                                    destination.glyph,
                                    color = if (selected) CyberPrimary else CyberMuted,
                                    style = androidx.compose.material3.MaterialTheme.typography.titleLarge,
                                    fontWeight = FontWeight.Bold
                                )
                            },
                            label = { Text(destination.label) },
                            colors = NavigationBarItemDefaults.colors(
                                selectedIconColor = CyberPrimary,
                                selectedTextColor = CyberPrimary,
                                indicatorColor = CyberPrimary.copy(alpha = 0.12f),
                                unselectedIconColor = CyberMuted,
                                unselectedTextColor = CyberMuted
                            )
                        )
                    }
                }
            }
        }
    ) { padding ->
        NavHost(navController = nav, startDestination = "dashboard", modifier = Modifier.fillMaxSize().padding(padding)) {
            composable("dashboard") {
                val context = LocalContext.current
                HomeScreen(
                    scans = scans,
                    liveProtectionEnabled = vm.liveProtectionEnabled,
                    notificationAccessEnabled = vm.notificationAccessEnabled,
                    onLiveProtectionChanged = vm::updateLiveProtectionEnabled,
                    onSettings = { nav.navigate("settings") { launchSingleTop = true } },
                    onHistory = { nav.navigate("history") { launchSingleTop = true } },
                    onThreats = { nav.navigate("threats") { launchSingleTop = true } },
                    onInspect = { openInspector("") },
                    onForensics = { nav.navigate("browser-forensics") { launchSingleTop = true } },
                    onQrInspector = { nav.navigate("qr-inspector") { launchSingleTop = true } },
                    onSafetyPulse = { nav.navigate("safety-pulse") { launchSingleTop = true } },
                    onNotificationAccess = { context.startActivity(Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS)) },
                    onOpenScan = { nav.navigate("result/$it") }
                )
            }
            composable("history") {
                HistoryScreen(scans = scans, onOpenScan = { nav.navigate("result/$it") })
            }
            composable("inspect") {
                key(inspectionSession) {
                    LinkXRayScreen(initialText = inspectionInitialText, saving = vm.savingManualScan,
                        onInspect = vm::inspectUrl,
                        error = vm.manualScanError, onSaveScan = vm::saveInspectedUrl, onBack = { nav.popBackStack() },
                        onForensics = { url ->
                            if (!vm.inspectingBrowser) vm.updateForensicsUrl(url)
                            nav.navigate("browser-forensics") { launchSingleTop = true }
                        })
                }
            }
            composable("browser-forensics") {
                BrowserForensicsScreen(url = vm.forensicsUrl, result = vm.forensicsResult,
                    running = vm.inspectingBrowser, onUrlChanged = vm::updateForensicsUrl,
                    onInspect = vm::inspectBrowser, onBack = { nav.popBackStack() })
            }
            composable("qr-inspector") {
                QrInspectorScreen(result = vm.qrResult, reading = vm.readingQr,
                    onReadPhoto = vm::decodeQr, onInspectUrl = openInspector,
                    onBack = { nav.popBackStack() })
            }
            composable("safety-pulse") {
                SafetyPulseScreen(scans = scans, onBack = { nav.popBackStack() })
            }
            composable("threats") {
                ThreatIntelligenceScreen(scans = scans, onOpenScan = { nav.navigate("result/$it") })
            }
            composable("settings") {
                val context = LocalContext.current
                SettingsScreen(
                    lightModeEnabled = vm.lightModeEnabled,
                    onLightModeChanged = vm::updateLightMode,
                    liveProtectionEnabled = vm.liveProtectionEnabled,
                    notificationAccessEnabled = vm.notificationAccessEnabled,
                    notificationPostingEnabled = vm.notificationPostingEnabled,
                    backendHealth = vm.backendHealth,
                    checkingBackend = vm.checkingBackend,
                    backendAddress = vm.backendAddress,
                    backendAccessKey = vm.backendAccessKey,
                    backendAddressError = vm.backendAddressError,
                    onSaveBackendAddress = vm::saveBackendAddress,
                    onLiveProtectionChanged = vm::updateLiveProtectionEnabled,
                    onNotificationAccess = { context.startActivity(Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS)) },
                    onNotificationPosting = {
                        context.startActivity(Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, context.packageName))
                    },
                    onRefreshBackend = vm::refreshBackendHealth
                )
            }
            composable("result/{scanId}") { entry ->
                val scanId = entry.arguments?.getString("scanId").orEmpty()
                val scanFlow = remember(scanId) { vm.scan(scanId) }
                val scan by scanFlow.collectAsStateWithLifecycle()
                ResultScreen(scan = scan, onBack = { if (!nav.popBackStack()) nav.navigate("dashboard") },
                    capturingScreenshot = vm.capturingScreenshotFor==scanId, screenshotRevision=vm.screenshotRevision,
                    screenshotError=vm.screenshotErrors[scanId], onCaptureScreenshot={ vm.captureScreenshot(scanId) },
                    requestingDeepScan = scanId in vm.requestingDeepScanIds,
                    manualReviewError = vm.manualReviewErrors[scanId],
                    onCheckAnyway = { vm.requestDeepScan(scanId) }
                )
            }
        }
    }
}

const val WARNING_SCAN_ID = "phishsense_warning_scan_id"
