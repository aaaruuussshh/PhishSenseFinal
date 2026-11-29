package com.phishsense.mobile.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.graphics.Color

private val DarkColors = with(CyberPalette) {
    darkColorScheme(
        primary = primary, onPrimary = background, secondary = cyan, onSecondary = background,
        background = background, onBackground = text, surface = surface, onSurface = text,
        surfaceVariant = surfaceRaised, onSurfaceVariant = muted, outline = divider, error = high
    )
}

private val LightColors = with(LightPalette) {
    lightColorScheme(
        primary = primary, onPrimary = Color.White,
        primaryContainer = surfaceBright, onPrimaryContainer = Color(0xFF07553D),
        secondary = cyan, onSecondary = Color.White,
        secondaryContainer = surfaceRaised, onSecondaryContainer = text,
        background = background, onBackground = text, surface = surface, onSurface = text,
        surfaceVariant = surfaceRaised, onSurfaceVariant = muted,
        outline = muted, outlineVariant = divider, error = high
    )
}

@Composable
fun PhishSenseTheme(lightMode: Boolean, content: @Composable () -> Unit) {
    CompositionLocalProvider(LocalPhishSensePalette provides if (lightMode) LightPalette else CyberPalette) {
        MaterialTheme(
            colorScheme = if (lightMode) LightColors else DarkColors,
            typography = PhishSenseTypography,
            content = content
        )
    }
}
