package com.phishsense.mobile.risk.v6

import com.google.gson.Gson
import java.io.File
import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Test

class V6ExportParityTest {
    private data class Vector(val url: String, val features: FloatArray, val classical: Double, val deep: Boolean)

    @Test
    fun preprocessingAndClassicalScoresMatchFrozenPython() {
        val repository = File("src/main/assets/url_v6")
        val suffixes = File(repository, "public_suffixes.txt").inputStream().use(::V6SuffixRules)
        val parameters = File(repository, "parameters.bin").inputStream().use(V6Parameters::load)
        val vectors = requireNotNull(javaClass.getResourceAsStream("/v6_parity.json")).reader().use {
            Gson().fromJson(it, Array<Vector>::class.java)
        }
        for ((index, case) in vectors.withIndex()) {
            val input = V6UrlInput.parse(case.url)
            assertNotNull("case $index", input)
            requireNotNull(input)
            assertEquals("shape for case $index", case.deep, input.deep)
            val features = input.features(suffixes, parameters.suspiciousTokens)
            assertArrayEquals("features for case $index", case.features, features, 0.000001f)
            assertEquals(
                "classical score for case $index", case.classical,
                parameters.classical(features, input.lexicalText()), 0.000002,
            )
        }
    }

    @Test
    fun rejectsUserInfoAndIgnoresQueryValuesInModelInputs() {
        assertNull(V6UrlInput.parse("https://student@example.org/help"))
        assertNull(V6UrlInput.parse("https://example.org/%broken"))
        val a = requireNotNull(V6UrlInput.parse("https://example.org/help?token=one&lang=en"))
        val b = requireNotNull(V6UrlInput.parse("https://example.org/help?token=two&lang=hi"))
        assertArrayEquals(a.queryTokens(), b.queryTokens())
        assertEquals(a.lexicalText(), b.lexicalText())
    }
}
