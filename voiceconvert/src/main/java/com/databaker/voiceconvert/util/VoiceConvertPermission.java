package com.databaker.voiceconvert.util;

import android.Manifest;
import android.app.Activity;
import android.content.Context;
import android.content.pm.PackageManager;

import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;

/**
 * 录音权限申请辅助类。
 *
 * <p>用于保证 {@code RECORD_AUDIO} 权限<b>只在用户点击"开始转换"时</b>申请，
 * 不得在应用启动、SDK 初始化阶段申请，避免构成"频繁索取权限"。</p>
 *
 * <p>用法：</p>
 * <pre>
 * if (!VoiceConvertPermission.ensureRecordAudioPermission(activity)) {
 *     return; // 已发起申请，等待 onRequestPermissionsResult
 * }
 * VoiceConvertManager.getInstance()...startFromMic(callBack);
 * </pre>
 *
 * @author 标贝科技
 */
public final class VoiceConvertPermission {

    /**
     * 录音权限申请请求码，接入方在 onRequestPermissionsResult 中比对。
     */
    public static final int REQUEST_CODE_RECORD_AUDIO = 10001;

    private VoiceConvertPermission() {
    }

    /**
     * 判断是否已获得录音权限。
     *
     * @param context 上下文
     * @return true 表示已授权
     */
    public static boolean hasRecordAudioPermission(Context context) {
        return ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO)
                == PackageManager.PERMISSION_GRANTED;
    }

    /**
     * 确保已获得录音权限。
     *
     * <p>已授权时直接返回 true；未授权时发起系统权限申请并返回 false，
     * 申请结果需在 {@code onRequestPermissionsResult} 中处理。</p>
     *
     * @param activity 发起申请的 Activity
     * @return true 表示已授权可直接开始录音；false 表示已发起申请
     */
    public static boolean ensureRecordAudioPermission(Activity activity) {
        if (hasRecordAudioPermission(activity)) {
            return true;
        }
        ActivityCompat.requestPermissions(activity,
                new String[]{Manifest.permission.RECORD_AUDIO},
                REQUEST_CODE_RECORD_AUDIO);
        return false;
    }
}