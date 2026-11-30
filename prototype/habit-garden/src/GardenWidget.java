package com.slumbergarden.habits;

import android.app.PendingIntent;
import android.appwidget.*;
import android.content.*;
import android.widget.RemoteViews;

public class GardenWidget extends AppWidgetProvider {
    @Override public void onUpdate(Context c, AppWidgetManager mgr, int[] ids) { refresh(c); }
    static void refresh(Context c) {
        int n = c.getSharedPreferences("garden", Context.MODE_PRIVATE).getInt("total",0);
        int stage = c.getSharedPreferences("garden", Context.MODE_PRIVATE).getInt("stage",n % 7);
        RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.garden);
        String prefix = "rose".equals(c.getSharedPreferences("garden", Context.MODE_PRIVATE).getString("theme", "")) ? "rose" : "stage";
        String themeName = prefix.equals("rose") ? "Spring Rose Garden" : "Early Summer Cottage Garden";
        v.setTextViewText(R.id.theme_name, themeName);
        v.setTextViewText(R.id.step_label, stage + "/7steps");
        v.setViewVisibility(R.id.segments, stage == 7 ? android.view.View.GONE : android.view.View.VISIBLE);
        int image = c.getResources().getIdentifier(prefix+stage,"drawable",c.getPackageName());
        v.setImageViewResource(R.id.scene,image);
        int[] steps = {R.id.step0, R.id.step1, R.id.step2, R.id.step3, R.id.step4, R.id.step5, R.id.step6};
        for (int i = 0; i < steps.length; i++) {
            v.setInt(steps[i], "setBackgroundColor", i < stage ? 0xffeef0e7 : 0x88e3e4df);
        }
        v.setContentDescription(R.id.scene, "現在の庭、7段階のうち" + stage + "段階");
        Intent open = new Intent(c,Main.class).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        v.setOnClickPendingIntent(R.id.card, PendingIntent.getActivity(c,0,open,PendingIntent.FLAG_IMMUTABLE));
        AppWidgetManager.getInstance(c).updateAppWidget(new ComponentName(c,GardenWidget.class),v);
    }
}
