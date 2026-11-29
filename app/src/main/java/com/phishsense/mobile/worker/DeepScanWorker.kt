package com.phishsense.mobile.worker

import android.content.Context
import androidx.work.Constraints
import androidx.work.CoroutineWorker
import androidx.work.Data
import androidx.work.ExistingWorkPolicy
import androidx.work.NetworkType
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.Operation
import androidx.work.WorkManager
import androidx.work.WorkerParameters
import com.phishsense.mobile.PhishSenseApplication
import com.phishsense.mobile.model.DeepScanRequest
import com.phishsense.mobile.warning.WarningNotifier
import com.phishsense.mobile.evidence.ScreenshotStore
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

class DeepScanWorker(context: Context, parameters: WorkerParameters) : CoroutineWorker(context, parameters) {
    override suspend fun doWork(): Result {
        val scanId = inputData.getString(SCAN_ID) ?: return Result.failure()
        val app = applicationContext as PhishSenseApplication
        val scan = app.scanRepository.findById(scanId) ?: return Result.failure()
        app.scanRepository.markRunning(scanId)
        val result = app.backendRepository.analyze(DeepScanRequest(scanId, scan.url, scan.localUrlScore, claimedBrand = scan.detectedBrand, modelVersion = scan.localModelVersion))
        withContext(Dispatchers.IO) { runCatching { ScreenshotStore.save(app,scanId,result.screenshotBase64) } }
        app.scanRepository.applyDeepResult(result)
        WarningNotifier.showDeepResult(applicationContext, scan, result)
        return Result.success()
    }
    companion object {
        private const val SCAN_ID = "scan_id"

        fun enqueue(context: Context, scanId: String): Operation {
            val request = OneTimeWorkRequestBuilder<DeepScanWorker>()
                .setInputData(Data.Builder().putString(SCAN_ID, scanId).build())
                .setConstraints(Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build())
                .build()
            return WorkManager.getInstance(context).enqueueUniqueWork("deep-scan-$scanId", ExistingWorkPolicy.KEEP, request)
        }
    }
}
