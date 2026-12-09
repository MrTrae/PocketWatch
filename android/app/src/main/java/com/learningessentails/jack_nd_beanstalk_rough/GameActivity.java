package com.learningessentails.jack_nd_beanstalk_rough;

import android.os.Bundle;
import android.util.Log;
import android.content.SharedPreferences;
import android.widget.Toast;
import java.util.ArrayList;
import androidx.activity.ComponentActivity;

public class GameActivity extends ComponentActivity {

    @Override
    protected void onCreate(Bundle savedInstanceState) {

        super.onCreate(savedInstanceState);

        setContentView(R.layout.activity_game);

        Log.i("PocketWatch", "GameActivity started");

    } // End of onCreate()

} // End of GameActivity class