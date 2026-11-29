package com.phishsense.mobile.risk.v6

import java.io.DataInputStream
import java.io.InputStream
import kotlin.math.exp
import kotlin.math.sqrt

/** Frozen classical branch, normalization arrays, and routing thresholds exported by export_android.py. */
internal class V6Parameters private constructor(
    val rootThreshold: Double,
    val deepThreshold: Double,
    val pathWeight: Double,
    val v5NeuralWeight: Double,
    private val lexicalWeight: Double,
    private val v5Mean: FloatArray,
    private val v5Std: FloatArray,
    private val v6Mean: FloatArray,
    private val v6Std: FloatArray,
    val suspiciousTokens: Set<String>,
    private val treeIntercept: Double,
    private val lexicalIntercept: Double,
    private val coefficients: DoubleArray,
    private val trees: List<Tree>,
) {
    fun v5Structure(features: FloatArray) = scale(features, v5Mean, v5Std)
    fun v6Structure(features: FloatArray) = scale(features, v6Mean, v6Std)

    fun classical(features: FloatArray, lexical: String): Double {
        val tree = sigmoid(treeIntercept + trees.sumOf { it.value(features) })
        val text = sigmoid(lexicalIntercept + lexicalContribution(lexical))
        return (1 - lexicalWeight) * tree + lexicalWeight * text
    }

    private fun lexicalContribution(text: String): Double {
        val points = text.codePoints().toArray()
        val seen = HashSet<Int>()
        var sum = 0.0
        for (width in 3..5) {
            for (start in 0..points.size - width) {
                val bytes = String(points, start, width).toByteArray(Charsets.UTF_8)
                val hash = murmur3(bytes)
                val index = (kotlin.math.abs(hash.toLong()) % coefficients.size).toInt()
                if (seen.add(index)) sum += coefficients[index]
            }
        }
        return if (seen.isEmpty()) 0.0 else sum / sqrt(seen.size.toDouble())
    }

    private data class Tree(
        val columns: IntArray,
        val thresholdsOrValues: DoubleArray,
        val left: IntArray,
        val right: IntArray,
    ) {
        fun value(features: FloatArray): Double {
            var node = 0
            while (columns[node] >= 0) {
                node = if (features[columns[node]].toDouble() <= thresholdsOrValues[node]) left[node] else right[node]
            }
            return thresholdsOrValues[node]
        }
    }

    companion object {
        const val FEATURE_COUNT = 61
        private const val HASH_FEATURES = 1 shl 18

        fun load(input: InputStream): V6Parameters = DataInputStream(input.buffered()).use { data ->
            require(data.readInt() == 0x50535636 && data.readInt() == 1 && data.readInt() == FEATURE_COUNT) {
                "Invalid V6 parameter format"
            }
            val weights = DoubleArray(5) { data.readDouble() }
            require(weights.all { it in 0.0..1.0 })
            val scalers = List(4) { FloatArray(FEATURE_COUNT) { data.readFloat() } }
            require(scalers.all { part -> part.all(Float::isFinite) } &&
                (scalers[1] + scalers[3]).all { it > 0f })
            val tokenCount = data.readInt()
            require(tokenCount in 1..128)
            val treeIntercept = data.readDouble()
            val tokens = List(tokenCount) {
                val bytes = ByteArray(data.readUnsignedByte())
                data.readFully(bytes)
                String(bytes, Charsets.US_ASCII)
            }.toSet()
            val lexicalIntercept = data.readDouble()
            require(treeIntercept.isFinite() && lexicalIntercept.isFinite())
            require(data.readInt() == HASH_FEATURES)
            val coefficients = DoubleArray(HASH_FEATURES) { data.readDouble() }
            val treeCount = data.readInt()
            require(treeCount in 1..512)
            val trees = List(treeCount) {
                val nodes = data.readInt()
                require(nodes in 1..512)
                val columns = IntArray(nodes)
                val raw = DoubleArray(nodes)
                val left = IntArray(nodes)
                val right = IntArray(nodes)
                for (node in 0 until nodes) {
                    columns[node] = data.readInt()
                    raw[node] = data.readDouble()
                    require(columns[node] in -1 until FEATURE_COUNT && raw[node].isFinite())
                    if (columns[node] >= 0) {
                        left[node] = data.readInt()
                        right[node] = data.readInt()
                        require(left[node] in node + 1 until nodes && right[node] in node + 1 until nodes)
                    }
                }
                Tree(columns, raw, left, right)
            }
            require(data.read() == -1)
            V6Parameters(
                weights[0], weights[1], weights[2], weights[3], weights[4],
                scalers[0], scalers[1], scalers[2], scalers[3],
                tokens, treeIntercept, lexicalIntercept, coefficients, trees,
            )
        }

        private fun scale(features: FloatArray, mean: FloatArray, std: FloatArray): FloatArray =
            FloatArray(FEATURE_COUNT) { ((features[it] - mean[it]) / std[it]).coerceIn(-20f, 20f) }

        private fun sigmoid(value: Double) = 1 / (1 + exp(-value))

        /** scikit-learn HashingVectorizer uses signed MurmurHash3 before taking the bucket magnitude. */
        private fun murmur3(bytes: ByteArray): Int {
            fun part(index: Int) = bytes[index].toInt() and 255
            fun mix(block: Int) = Integer.rotateLeft(block * 0xcc9e2d51.toInt(), 15) * 0x1b873593
            var hash = 0
            var index = 0
            while (index + 4 <= bytes.size) {
                val word = part(index) or (part(index + 1) shl 8) or (part(index + 2) shl 16) or (part(index + 3) shl 24)
                hash = Integer.rotateLeft(hash xor mix(word), 13) * 5 + 0xe6546b64.toInt()
                index += 4
            }
            var tail = 0
            for (offset in index until bytes.size) tail = tail or (part(offset) shl (8 * (offset - index)))
            hash = hash xor mix(tail) xor bytes.size
            hash = (hash xor (hash ushr 16)) * 0x85ebca6b.toInt()
            hash = (hash xor (hash ushr 13)) * 0xc2b2ae35.toInt()
            return hash xor (hash ushr 16)
        }
    }
}
