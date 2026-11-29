package com.phishsense.mobile.message.url

import org.junit.Assert.assertEquals
import org.junit.Test

class UrlExtractorTest {

    @Test
    fun extractsUrlWithPathAndQuery() {
        assertEquals(
            listOf("https://example.com/login?id=1"),
            UrlExtractor.extract("Open https://example.com/login?id=1")
        )
    }

    @Test
    fun extractsMultipleUrlsAndDeduplicatesTrailingPunctuation() {
        assertEquals(
            listOf("https://one.example/path", "https://two.example/test"),
            UrlExtractor.extract(
                "https://one.example/path, https://two.example/test. https://one.example/path!"
            )
        )
    }

    @Test
    fun returnsEmptyListWhenMessageHasNoUrl() {
        assertEquals(emptyList<String>(), UrlExtractor.extract("Your parcel has arrived."))
    }

    @Test fun acceptsBareAndWwwDomainsPreservingPathAndQuery() {
        assertEquals(listOf("https://rnicrosoft.example/verify?ref=A%2Fb", "https://www.microsoft.com/"),
            UrlExtractor.extract("Check rnicrosoft.example/verify?ref=A%2Fb and www.microsoft.com/"))
    }

    @Test fun bareAndHttpsCopiesAreDeduplicated() {
        assertEquals(listOf("https://paypal-verify.example/login"),
            UrlExtractor.extract("paypal-verify.example/login, https://paypal-verify.example/login!"))
    }

    @Test fun emailOtherSchemesAndVersionNumbersAreIgnored() {
        assertEquals(emptyList<String>(),
            UrlExtractor.extract("Contact user@mail.example.com or ftp://files.example.com; version 1.2.3"))
    }

    @Test fun keepsBalancedBracketsAndExplicitHttp() {
        assertEquals(listOf("http://example.com/a_(b)", "https://example.com/test?q=a%20b"),
            UrlExtractor.extract("(http://example.com/a_(b)) [example.com/test?q=a%20b]"))
    }
}
