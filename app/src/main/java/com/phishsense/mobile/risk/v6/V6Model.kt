package com.phishsense.mobile.risk.v6

import ai.onnxruntime.OnnxTensor
import ai.onnxruntime.OrtEnvironment
import ai.onnxruntime.OrtSession
import android.content.res.AssetManager
import java.nio.FloatBuffer
import java.nio.LongBuffer

internal data class V6Score(val value: Double, val review: Boolean)

internal class V6Model private constructor(
    private val parameters: V6Parameters,
    private val suffixRules: V6SuffixRules,
    private val environment: OrtEnvironment,
    private val base: OrtSession,
    private val path: OrtSession,
) {
    fun score(url: String): V6Score? {
        val input = V6UrlInput.parse(url) ?: return null
        val features = input.features(suffixRules, parameters.suspiciousTokens)
        val classical = parameters.classical(features, input.lexicalText())
        val old = integerTensor(input.hostTokens(), 1, 112).use { host ->
            integerTensor(input.pathTokens(), 1, 176).use { route ->
                structureTensor(parameters.v5Structure(features)).use { structure ->
                    predict(base, mapOf("host" to host, "path" to route, "structure" to structure))
                }
            }
        }
        val v5 = (1 - parameters.v5NeuralWeight) * classical + parameters.v5NeuralWeight * old
        if (!input.deep) return validScore(v5, parameters.rootThreshold)
        val focused = integerTensor(input.hostTokens(), 1, 112).use { host ->
            integerTensor(input.pathWindowTokens(), 1, 8, 64).use { windows ->
                integerTensor(input.queryTokens(), 1, 72).use { query ->
                    structureTensor(parameters.v6Structure(features)).use { structure ->
                        predict(path, mapOf("host" to host, "windows" to windows, "query" to query, "structure" to structure))
                    }
                }
            }
        }
        val score = parameters.pathWeight * focused + (1 - parameters.pathWeight) * v5
        return validScore(score, parameters.deepThreshold)
    }

    private fun integerTensor(values: LongArray, vararg shape: Long): OnnxTensor =
        OnnxTensor.createTensor(environment, LongBuffer.wrap(values), shape)

    private fun structureTensor(features: FloatArray): OnnxTensor =
        OnnxTensor.createTensor(environment, FloatBuffer.wrap(features), longArrayOf(1, V6Parameters.FEATURE_COUNT.toLong()))

    private fun predict(session: OrtSession, inputs: Map<String, OnnxTensor>): Double =
        session.run(inputs).use { (it[0].value as FloatArray).single().toDouble() }

    private fun validScore(value: Double, threshold: Double): V6Score? =
        if (value in 0.0..1.0) V6Score(value, value >= threshold) else null

    companion object {
        fun load(assets: AssetManager): V6Model {
            val directory = "url_v6"
            val parameters = assets.open("$directory/parameters.bin").use(V6Parameters::load)
            val suffixes = assets.open("$directory/public_suffixes.txt").use(::V6SuffixRules)
            val environment = OrtEnvironment.getEnvironment()
            OrtSession.SessionOptions().use { options ->
                options.setIntraOpNumThreads(1)
                options.setInterOpNumThreads(1)
                val base = environment.createSession(assets.open("$directory/v5_neural.onnx").use { it.readBytes() }, options)
                try {
                    val path = environment.createSession(assets.open("$directory/v6_path.onnx").use { it.readBytes() }, options)
                    return V6Model(parameters, suffixes, environment, base, path)
                } catch (error: Exception) {
                    base.close()
                    throw error
                } catch (error: LinkageError) {
                    base.close()
                    throw error
                }
            }
        }
    }
}
