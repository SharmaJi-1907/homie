package io.github.sharmaji1907.homie

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { MaterialTheme { HomeScreen() } }
    }
}

/** Week-0 placeholder for the home screen: two giant buttons that do nothing yet. */
@Composable
fun HomeScreen() {
    Surface(Modifier.fillMaxSize()) {
        Column(
            modifier = Modifier.safeDrawingPadding().padding(24.dp),
            verticalArrangement = Arrangement.spacedBy(24.dp, Alignment.CenterVertically),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            BigButton(stringResource(R.string.home_put_away_button))
            BigButton(stringResource(R.string.home_ask_button))
            Text(stringResource(R.string.home_skeleton_note), style = MaterialTheme.typography.bodyLarge)
        }
    }
}

@Composable
private fun BigButton(label: String) {
    Button(
        onClick = {},
        modifier = Modifier.fillMaxWidth().heightIn(min = 96.dp),
    ) {
        Text(label, style = MaterialTheme.typography.headlineMedium)
    }
}

@Preview(showBackground = true, fontScale = 2f)
@Composable
private fun HomeScreenPreview() {
    MaterialTheme { HomeScreen() }
}
