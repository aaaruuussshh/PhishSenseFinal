package com.phishsense.mobile.ui.theme

import androidx.compose.runtime.Composable
import androidx.compose.runtime.Immutable
import androidx.compose.runtime.ReadOnlyComposable
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color

@Immutable
internal data class PhishSensePalette(
    val background: Color,
    val surface: Color,
    val surfaceRaised: Color,
    val surfaceBright: Color,
    val primary: Color,
    val cyan: Color,
    val text: Color,
    val muted: Color,
    val divider: Color,
    val low: Color,
    val medium: Color,
    val high: Color,
    val unavailable: Color,
    val shieldCheck: Color
)

internal val CyberPalette = PhishSensePalette(
    background = Color(0xFF051014),
    surface = Color(0xFF0A1A20),
    surfaceRaised = Color(0xFF0D2228),
    surfaceBright = Color(0xFF123039),
    primary = Color(0xFF00E6A8),
    cyan = Color(0xFF55D7E8),
    text = Color(0xFFE9F4F5),
    muted = Color(0xFF9CB4BA),
    divider = Color(0xFF18363E),
    low = Color(0xFF00D99A),
    medium = Color(0xFFFFB12B),
    high = Color(0xFFFF4653),
    unavailable = Color(0xFFAFBBC0),
    shieldCheck = Color(0xFF06342B)
)

internal val LightPalette = PhishSensePalette(
    background = Color(0xFFF6F8F5),
    surface = Color(0xFFFFFFFF),
    surfaceRaised = Color(0xFFEDF3EF),
    surfaceBright = Color(0xFFDDEFE5),
    primary = Color(0xFF12664E),
    cyan = Color(0xFF1B5D74),
    text = Color(0xFF182824),
    muted = Color(0xFF465B54),
    divider = Color(0xFFCDDAD2),
    low = Color(0xFF14634B),
    medium = Color(0xFF8B4A09),
    high = Color(0xFFA02631),
    unavailable = Color(0xFF52616C),
    shieldCheck = Color.White
)

internal val LocalPhishSensePalette = staticCompositionLocalOf { CyberPalette }

val CyberBackground: Color
    @Composable @ReadOnlyComposable get() = LocalPhishSensePalette.current.background

val CyberSurface: Color
    @Composable @ReadOnlyComposable get() = LocalPhishSensePalette.current.surface

val CyberSurfaceRaised: Color
    @Composable @ReadOnlyComposable get() = LocalPhishSensePalette.current.surfaceRaised

val CyberSurfaceBright: Color
    @Composable @ReadOnlyComposable get() = LocalPhishSensePalette.current.surfaceBright

val CyberPrimary: Color
    @Composable @ReadOnlyComposable get() = LocalPhishSensePalette.current.primary

val CyberCyan: Color
    @Composable @ReadOnlyComposable get() = LocalPhishSensePalette.current.cyan

val CyberText: Color
    @Composable @ReadOnlyComposable get() = LocalPhishSensePalette.current.text

val CyberMuted: Color
    @Composable @ReadOnlyComposable get() = LocalPhishSensePalette.current.muted

val CyberDivider: Color
    @Composable @ReadOnlyComposable get() = LocalPhishSensePalette.current.divider

val CyberLow: Color
    @Composable @ReadOnlyComposable get() = LocalPhishSensePalette.current.low

val CyberMedium: Color
    @Composable @ReadOnlyComposable get() = LocalPhishSensePalette.current.medium

val CyberHigh: Color
    @Composable @ReadOnlyComposable get() = LocalPhishSensePalette.current.high

val CyberUnavailable: Color
    @Composable @ReadOnlyComposable get() = LocalPhishSensePalette.current.unavailable

internal val ShieldCheckColor: Color
    @Composable @ReadOnlyComposable get() = LocalPhishSensePalette.current.shieldCheck
