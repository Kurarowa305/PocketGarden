package com.slumbergarden.habits;

import android.app.Activity;
import android.content.Intent;
import android.content.ActivityNotFoundException;
import android.widget.Toast;
import android.os.Bundle;
import android.webkit.*;

public class Main extends Activity {
    private WebView view;
    @Override public void onCreate(Bundle saved) {
        super.onCreate(saved);
        getWindow().setStatusBarColor(0xfff8f7f0);
        getWindow().setNavigationBarColor(0xfff8f7f0);
        getWindow().getDecorView().setSystemUiVisibility(8192 | 16);
        view = new WebView(this);
        view.getSettings().setJavaScriptEnabled(true);
        view.getSettings().setDomStorageEnabled(true);
        view.getSettings().setAllowContentAccess(false);
        view.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView w, WebResourceRequest r) { return true; }
        });
        view.addJavascriptInterface(new WidgetBridge(), "GardenDevice");
        setContentView(view);
        view.loadUrl("file:///android_asset/index.html");
    }
    private class WidgetBridge {
        @JavascriptInterface public void shareImage(String asset, String filename) {
            if (!GardenImages.valid(asset)) return;
            android.net.Uri uri = GardenImages.uri(Main.this, asset, filename);
            runOnUiThread(() -> {
                Intent send = new Intent(Intent.ACTION_SEND).setType("image/webp")
                    .putExtra(Intent.EXTRA_STREAM, uri)
                    .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                send.setClipData(android.content.ClipData.newRawUri("庭画像", uri));
                Intent save = new Intent(Main.this, SaveGarden.class).setData(uri);
                Intent chooser = Intent.createChooser(send, "庭画像を共有");
                chooser.putExtra(Intent.EXTRA_INITIAL_INTENTS, new Intent[]{save});
                try {
                    startActivity(chooser);
                } catch (ActivityNotFoundException e) {
                    Toast.makeText(Main.this, "共有画面を開けませんでした", Toast.LENGTH_SHORT).show();
                }
            });
        }
        @JavascriptInterface public void update(int stage, String theme) {
            getSharedPreferences("garden", MODE_PRIVATE).edit().putInt("stage", Math.max(0,Math.min(7,stage))).putString("theme",theme).apply();
            GardenWidget.refresh(Main.this);
        }
    }
    @Override public void onBackPressed() {
        view.evaluateJavascript("window.goBack ? goBack() : false", result -> {
            if (!"true".equals(result)) super.onBackPressed();
        });
    }
    @Override public void onResume() {
        super.onResume();
        if (view != null) view.evaluateJavascript("window.refreshDay && refreshDay()", null);
    }
}
