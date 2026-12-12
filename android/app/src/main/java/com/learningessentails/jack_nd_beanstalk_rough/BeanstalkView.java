package com.learningessentails.jack_nd_beanstalk_rough;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.util.AttributeSet;
import android.view.View;

public class BeanstalkView extends View {

    // Drawing configuration
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);

    // Gameplay progress
    private int climbProgress = 0;
    private int winLevel = 20;

    // Constructor for XML layout integration
    public BeanstalkView(Context context, AttributeSet attrs) {
        super(context, attrs);
    }

    // Receive updated gameplay progress
    public void updateProgress(int climbProgress, int winLevel) {

        this.climbProgress = climbProgress;
        this.winLevel = Math.max(1, winLevel);

        // Request the Canvas to redraw
        invalidate();
    }

    @Override
    protected void onDraw(Canvas canvas) {

        super.onDraw(canvas);

        float width = getWidth();
        float height = getHeight();

        float centerX = width / 2f;
        float bottom = height * 0.90f;
        float top = height * 0.10f;

        // Calculate current climbing position
        float progress = Math.min(1f,
                Math.max(0f, (float) climbProgress / winLevel));

        float currentHeight =
                bottom - ((bottom - top) * progress);

        // Draw the background
        canvas.drawColor(Color.parseColor("#163A2D"));

        // Draw the beanstalk
        paint.setColor(Color.parseColor("#4CAF50"));
        paint.setStrokeWidth(width * 0.025f);
        paint.setStrokeCap(Paint.Cap.ROUND);

        canvas.drawLine(
                centerX, bottom,
                centerX, top,
                paint
        );

        // Draw beanstalk leaves
        paint.setColor(Color.parseColor("#81C784"));

        for (int i = 1; i <= 5; i++) {

            float leafY = bottom -
                    ((bottom - top) * i / 6f);

            float leafX = centerX +
                    (i % 2 == 0 ? width * 0.06f : -width * 0.06f);

            canvas.drawOval(
                    leafX - width * 0.05f,
                    leafY - height * 0.035f,
                    leafX + width * 0.05f,
                    leafY + height * 0.035f,
                    paint
            );
        }

        // Draw the player's position
        paint.setColor(Color.parseColor("#D4AF37"));

        canvas.drawCircle(
                centerX,
                currentHeight,
                Math.min(width, height) * 0.045f,
                paint
        );

    } // End of onDraw()

} // End of BeanstalkView class
