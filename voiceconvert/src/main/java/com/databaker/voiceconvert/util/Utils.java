package com.databaker.voiceconvert.util;

import android.util.Log;

/**
 * SDK 内部日志工具。
 *
 * <p>出于个人信息保护考虑，调试日志<b>默认关闭</b>，避免音频长度、
 * 请求参数等敏感信息通过 Logcat 泄露。接入方在调试阶段可调用
 * {@link #setDebug(boolean)} 临时开启。</p>
 *
 * @author 标贝科技
 */
public class Utils {

    private static final String TAG = "dbvclog";

    /**
     * 是否打印调试日志，默认关闭。
     */
    private static boolean isPrintLog = false;

    /**
     * 开启或关闭调试日志。
     *
     * <p>正式发布的应用请保持关闭，仅在开发调试阶段开启。</p>
     *
     * @param debug true 开启，false 关闭
     */
    public static void setDebug(boolean debug) {
        isPrintLog = debug;
    }

    public static boolean isDebug() {
        return isPrintLog;
    }

    public static void log(String msg) {
        if (isPrintLog) {
            Log.d(TAG, msg);
        }
    }
}