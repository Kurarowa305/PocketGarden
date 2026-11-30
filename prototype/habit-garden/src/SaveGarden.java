package com.slumbergarden.habits;

import android.app.Activity;
import android.content.Intent;
import android.content.ActivityNotFoundException;
import android.os.Bundle;
import android.net.Uri;
import android.widget.Toast;
import java.io.*;

public class SaveGarden extends Activity {
    @Override public void onCreate(Bundle saved) {
        super.onCreate(saved);
        Uri source = getIntent().getData();
        if (source == null || !GardenImages.valid(source.getLastPathSegment())) { finish(); return; }
        if (saved == null) {
            Intent picker = new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                .setType("image/webp").putExtra(Intent.EXTRA_TITLE,source.getQueryParameter("name"));
            try { startActivityForResult(picker, 1); }
            catch (ActivityNotFoundException e) { done("保存先を開けませんでした"); }
        }
    }
    private void done(String message) {
        Toast.makeText(this,message,Toast.LENGTH_SHORT).show();
        finish();
    }
    @Override protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request,result,data);
        if (request != 1 || result != RESULT_OK || data == null || data.getData() == null) { finish(); return; }
        new Thread(() -> {
            try (InputStream in = getAssets().open(getIntent().getData().getLastPathSegment());
                 OutputStream out = getContentResolver().openOutputStream(data.getData(),"wt")) {
                if (out == null) throw new IOException();
                GardenImages.copy(in,out);
            } catch (IOException | SecurityException e) {
                runOnUiThread(() -> done("保存できませんでした")); return;
            }
            runOnUiThread(() -> done("庭画像を保存しました"));
        }).start();
    }
}
