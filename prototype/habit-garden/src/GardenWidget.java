package com.slumbergarden.habits;

import android.app.PendingIntent;
import android.appwidget.*;
import android.content.*;
import android.widget.RemoteViews;

public class GardenWidget extends AppWidgetProvider {
    @Override public void onUpdate(Context c, AppWidgetManager mgr, int[] ids) { refresh(c); }
    static void refresh(Context c) {
        int n = c.getSharedPreferences("garden", Context.MODE_PRIVATE).getInt("total",0);
        int stage = n % 7;
        RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.garden);
        int image = c.getResources().getIdentifier("stage"+stage,"drawable",c.getPackageName());
        v.setImageViewResource(R.id.scene,image);
        v.setTextViewText(R.id.count,"第"+(n/7+1)+"の庭　 ·　"+stage+" / 7 回");
        Intent open = new Intent(c,Main.class).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        v.setOnClickPendingIntent(R.id.card, PendingIntent.getActivity(c,0,open,PendingIntent.FLAG_IMMUTABLE));
        AppWidgetManager.getInstance(c).updateAppWidget(new ComponentName(c,GardenWidget.class),v);
    }
}
