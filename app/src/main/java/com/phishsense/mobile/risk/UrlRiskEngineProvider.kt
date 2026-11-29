package com.phishsense.mobile.risk

import android.content.res.AssetManager
import android.util.Log
import com.phishsense.mobile.risk.v6.V6Model
import com.phishsense.mobile.risk.v6.V6UrlRiskEngine
import java.util.concurrent.atomic.AtomicBoolean

object UrlRiskEngineProvider {
    fun create(assets: AssetManager): UrlRiskEngine {
        val reported = AtomicBoolean(false)
        fun <T> modelOperation(block: () -> T): T? = try {
            block()
        } catch (error: Exception) {
            if (reported.compareAndSet(false, true)) Log.w("PhishSenseV6", "Unavailable: ${error.javaClass.simpleName}")
            null
        } catch (error: LinkageError) {
            if (reported.compareAndSet(false, true)) Log.w("PhishSenseV6", "Unavailable: ${error.javaClass.simpleName}")
            null
        }
        val model by lazy { modelOperation { V6Model.load(assets) } }
        return V6UrlRiskEngine(HeuristicUrlRiskEngine()) { url -> modelOperation { model?.score(url) } }
    }
}
