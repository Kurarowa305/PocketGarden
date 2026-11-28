package com.slumbergarden.habits;

import android.app.Activity;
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
        @JavascriptInterface public void update(int total) {
            getSharedPreferences("garden", MODE_PRIVATE).edit().putInt("total", Math.max(0,total)).apply();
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
