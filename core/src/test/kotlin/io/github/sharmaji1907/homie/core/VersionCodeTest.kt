package io.github.sharmaji1907.homie.core

import org.junit.Assert.assertEquals
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Test

class VersionCodeTest {
    @Test
    fun `release names become the documented codes`() {
        assertEquals(10000, VersionCode.of("1.0.0"))
        assertEquals(10100, VersionCode.of("1.1.0"))
        assertEquals(11002, VersionCode.of("1.10.2"))
    }

    @Test
    fun `a later release always has a higher code`() {
        val order = listOf("1.0.0", "1.0.1", "1.0.99", "1.1.0", "1.9.0", "1.10.0", "2.0.0")
        val codes = order.map(VersionCode::of)
        assertTrue(codes.zipWithNext().all { (a, b) -> a < b })
    }

    @Test
    fun `names that do not look like a release are refused`() {
        for (bad in listOf("", "1.0", "v1.0.0", "1.0.0-beta", "1.100.0")) {
            assertThrows(IllegalArgumentException::class.java) { VersionCode.of(bad) }
        }
    }
}
