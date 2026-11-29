package com.phishsense.mobile

import android.app.Application
import androidx.room.Room
import com.phishsense.mobile.data.ScanRepository
import com.phishsense.mobile.data.local.PhishSenseDatabase
import com.phishsense.mobile.network.ConfigurableBackendRepository
import com.phishsense.mobile.network.BackendRepository
import com.phishsense.mobile.risk.UrlRiskEngine
import com.phishsense.mobile.risk.UrlRiskEngineProvider

class PhishSenseApplication : Application() {
    val urlRiskEngine: UrlRiskEngine by lazy { UrlRiskEngineProvider.create(assets) }
    lateinit var scanRepository: ScanRepository
        private set
    lateinit var backendRepository: BackendRepository
        private set
    lateinit var protectionSettings: ProtectionSettings
        private set

    override fun onCreate() {
        super.onCreate()
        val database = Room.databaseBuilder(this, PhishSenseDatabase::class.java, "phishsense.db")
            .addMigrations(PhishSenseDatabase.MIGRATION_1_2)
            .build()
        scanRepository = ScanRepository(database.scanDao())
        protectionSettings = ProtectionSettings(this)
        backendRepository = ConfigurableBackendRepository(
            baseUrl = { protectionSettings.backendBaseUrl },
            accessKey = { protectionSettings.backendAccessKey }
        )
    }
}
