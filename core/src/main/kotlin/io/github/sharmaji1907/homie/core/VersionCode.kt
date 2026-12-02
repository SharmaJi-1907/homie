package io.github.sharmaji1907.homie.core

/**
 * Turns a release name such as "1.10.2" into the integer Android compares for updates:
 * major × 10000 + minor × 100 + patch (docs/API.md, section 3). Minor and patch stay below 100.
 */
object VersionCode {
    private val pattern = Regex("""(\d{1,3})\.(\d{1,2})\.(\d{1,2})""")

    fun of(versionName: String): Int {
        val match =
            requireNotNull(pattern.matchEntire(versionName)) {
                "Version must look like 1.2.3"
            }
        val (major, minor, patch) = match.destructured
        return major.toInt() * 10_000 + minor.toInt() * 100 + patch.toInt()
    }
}
