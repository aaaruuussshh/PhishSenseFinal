package com.phishsense.mobile.message.context

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class MessageContextReviewTest {
    private val plainLink = "https://example.com/student/bulletin"

    @Test
    fun sameUrlWithUrgentVoucherMessageProducesContextReasonsOnlyForTheLure() {
        val lure = "Pay the fee to claim your voucher before midnight. $plainLink"
        val schedule = "The reading-room schedule has been published. $plainLink"
        assertEquals(
            listOf(MessageContextReview.PAYMENT_REQUEST, MessageContextReview.REWARD_REQUEST,
                MessageContextReview.TIME_PRESSURE),
            MessageContextReview.reasons(lure, "Campus bulletin", listOf(plainLink))
        )
        assertTrue(MessageContextReview.reasons(schedule, "Campus bulletin", listOf(plainLink)).isEmpty())
    }

    @Test
    fun aNamedBankOnUnrelatedHostRequiresBothAnActionAndDomainMismatch() {
        val reasons = MessageContextReview.reasons("Please enter your OTP. $plainLink", "HDFC Bank", listOf(plainLink))
        assertEquals(listOf(MessageContextReview.CREDENTIAL_REQUEST, MessageContextReview.DOMAIN_MISMATCH), reasons)
        assertTrue(MessageContextReview.reasons("Latest notice: $plainLink", "HDFC Bank", listOf(plainLink)).isEmpty())
    }

    @Test
    fun officialSubdomainDoesNotTriggerAnIdentityMismatch() {
        val destination = "https://www.icici.bank.in/example"
        assertTrue(MessageContextReview.reasons("Please enter your OTP. $destination", "ICICI Bank", listOf(destination)).isEmpty())
    }

    @Test
    fun adviceAgainstSharingSecretsDoesNotTriggerAnEscalation() {
        val text = "Urgent security notice. Never share your OTP. $plainLink"
        assertTrue(MessageContextReview.reasons(text, "ICICI Bank", listOf(plainLink)).isEmpty())
    }

    @Test
    fun urlQueryDoesNotCountAsMessageWording() {
        val destination = "$plainLink?note=pay+a+fee+before+midnight"
        assertTrue(MessageContextReview.reasons("Sharing: $destination", null, listOf(destination)).isEmpty())
    }

    @Test
    fun ambiguousMultipleDestinationsAndCredentialBearingUrlsDoNotAddContextReasons() {
        val text = "Urgent. Send a voucher code immediately. $plainLink"
        assertTrue(MessageContextReview.reasons(text, null, listOf(plainLink, "https://example.org")).isEmpty())
        assertTrue(MessageContextReview.reasons(text, null, listOf("https://name@example.com")).isEmpty())
    }

    @Test
    fun localAndLiteralDestinationsDoNotExpandAutomaticRouting() {
        val urgent = "Urgent. Pay the fee before midnight."
        assertTrue(MessageContextReview.reasons(urgent, null, listOf("http://lab.localhost/")).isEmpty())
        assertTrue(MessageContextReview.reasons(urgent, null, listOf("http://10.0.0.1/")).isEmpty())
    }
}
