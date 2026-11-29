package com.phishsense.mobile.message.model

data class IncomingMessage(
    val id: String,
    val sourcePackage: String?,
    val sender: String?,
    val text: String,
    val timestamp: Long,
    val urls: List<String>
)
