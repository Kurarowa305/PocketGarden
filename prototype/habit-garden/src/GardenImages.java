package com.slumbergarden.habits;

import android.content.*;
import android.database.Cursor;
import android.database.MatrixCursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import android.provider.OpenableColumns;
import java.io.*;

public class GardenImages extends ContentProvider {
    static boolean valid(String asset) {
        return asset != null && asset.matches("(garden|rose)[0-7]\\.webp");
    }
    static Uri uri(Context context, String asset, String name) {
        return new Uri.Builder().scheme("content").authority(context.getPackageName()+".images")
            .appendPath(asset).appendQueryParameter("name", name).build();
    }
    @Override public boolean onCreate() { return true; }
    @Override public String getType(Uri uri) { return "image/webp"; }
    private synchronized File image(Uri uri) throws IOException {
        String asset = uri.getLastPathSegment();
        if (!valid(asset)) throw new FileNotFoundException();
        File file = new File(getContext().getCacheDir(), asset);
        if (!file.exists()) {
            File temp = File.createTempFile("garden-image", ".tmp", getContext().getCacheDir());
            try {
                try (InputStream in = getContext().getAssets().open(asset);
                     OutputStream out = new FileOutputStream(temp)) {
                    copy(in, out);
                }
                if (!temp.renameTo(file)) throw new IOException();
            } finally { temp.delete(); }
        }
        return file;
    }
    static void copy(InputStream in, OutputStream out) throws IOException {
        byte[] buffer = new byte[16384];
        int n;
        while ((n = in.read(buffer)) != -1) out.write(buffer, 0, n);
    }
    @Override public ParcelFileDescriptor openFile(Uri uri, String mode) throws FileNotFoundException {
        if (!"r".equals(mode)) throw new FileNotFoundException();
        try { return ParcelFileDescriptor.open(image(uri), ParcelFileDescriptor.MODE_READ_ONLY); }
        catch (IOException e) { throw new FileNotFoundException(e.toString()); }
    }
    @Override public Cursor query(Uri uri, String[] columns, String filter, String[] args, String sort) {
        if (columns == null) columns = new String[]{OpenableColumns.DISPLAY_NAME, OpenableColumns.SIZE};
        MatrixCursor cursor = new MatrixCursor(columns);
        MatrixCursor.RowBuilder row = cursor.newRow();
        for (String col : columns) {
            if (OpenableColumns.DISPLAY_NAME.equals(col)) row.add(uri.getQueryParameter("name"));
            else if (OpenableColumns.SIZE.equals(col)) {
                try { row.add(image(uri).length()); } catch (IOException e) { row.add(null); }
            } else row.add(null);
        }
        return cursor;
    }
    @Override public Uri insert(Uri u, ContentValues v) { throw new UnsupportedOperationException(); }
    @Override public int update(Uri u, ContentValues v, String s, String[] a) { throw new UnsupportedOperationException(); }
    @Override public int delete(Uri u, String s, String[] a) { throw new UnsupportedOperationException(); }
}
