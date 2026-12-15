package com.baker.sdk.demo.base;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;

import com.baker.sdk.basecomponent.BakerBaseConstants;
import com.databaker.voiceconvert.VoiceConvertPrivacyConfig;

/**
 * Demo 隐私政策同意管理。
 *
 * <p>演示正式应用应具备的合规流程：</p>
 * <ol>
 *     <li>首次进入时弹窗展示隐私政策摘要，用户可选择"同意"或"不同意"；</li>
 *     <li>用户点击"同意"后才把 SDK 的隐私门禁置为 true，之后才允许采集音频；</li>
 *     <li>用户点击"不同意"则不初始化、不申请任何权限，直接退出；</li>
 *     <li>同意状态持久化，撤回同意时可再次置为 false。</li>
 * </ol>
 *
 * @author 标贝科技
 */
public final class PrivacyConsent {

    private static final String SP_NAME = "sp_privacy_consent";
    private static final String KEY_AGREED = "key_agreed_voice_convert";

    private PrivacyConsent() {
    }

    /**
     * 用户是否已同意隐私政策。
     */
    public static boolean isAgreed(Context context) {
        if (context == null) {
            return false;
        }
        SharedPreferences sp = context.getApplicationContext()
                .getSharedPreferences(SP_NAME, Context.MODE_PRIVATE);
        return sp.getBoolean(KEY_AGREED, false);
    }

    /**
     * 记录同意状态，并同步到 SDK 的隐私门禁与上报开关。
     *
     * @param agreed true 表示同意
     */
    public static void setAgreed(Context context, boolean agreed) {
        if (context == null) {
            return;
        }
        context.getApplicationContext()
                .getSharedPreferences(SP_NAME, Context.MODE_PRIVATE)
                .edit().putBoolean(KEY_AGREED, agreed).apply();
        applyToSdk(agreed);
    }

    /**
     * 把同意状态同步给 SDK。
     *
     * <p>未同意时同时保持统计与崩溃上报关闭，符合"未同意不得处理"的要求。</p>
     */
    public static void applyToSdk(boolean agreed) {
        VoiceConvertPrivacyConfig.setPrivacyPolicyAgreed(agreed);
        BakerBaseConstants.setStatisticsEnabled(agreed);
        BakerBaseConstants.setCrashReportEnabled(agreed);
    }

    /**
     * 校验是否已同意；已同意立即执行 {@code onAgreed}，否则弹窗询问。
     *
     * @param activity 当前页面
     * @param onAgreed 已同意或用户点击"同意"后的回调
     */
    public static void require(final Activity activity, final Runnable onAgreed) {
        if (activity == null || activity.isFinishing()) {
            return;
        }
        if (isAgreed(activity)) {
            applyToSdk(true);
            if (onAgreed != null) {
                onAgreed.run();
            }
            return;
        }
        showDialog(activity, onAgreed, activity::finish);
    }

    /**
     * 展示隐私政策弹窗。
     *
     * @param activity 当前页面
     * @param onAgreed 点击"同意"后的回调
     * @param onRefused 点击"不同意"后的回调
     */
    public static void showDialog(final Activity activity,
                                  final Runnable onAgreed,
                                  final Runnable onRefused) {
        if (activity == null || activity.isFinishing()) {
            return;
        }
        new AlertDialog.Builder(activity)
                .setTitle("隐私政策")
                .setMessage("本 Demo 用于演示标贝声音转换 SDK 的接入方式。\n\n"
                        + "在您开始使用声音转换功能前，请阅读并同意《标贝声音转换 SDK 隐私政策》。\n\n"
                        + "SDK 将处理以下信息：\n"
                        + "· 语音音频信息：用于将您的声音转换为目标音色，转换完成后不存储；\n"
                        + "· 网络状态与设备型号：用于连接与兼容性适配；\n"
                        + "· 不收集 MAC、IMEI、通讯录、位置等信息；\n"
                        + "· 录音权限仅在您点击“开始录音”时申请。")
                .setPositiveButton("同意", (dialog, which) -> {
                    setAgreed(activity, true);
                    if (onAgreed != null) {
                        onAgreed.run();
                    }
                })
                .setNegativeButton("不同意", (dialog, which) -> {
                    setAgreed(activity, false);
                    if (onRefused != null) {
                        onRefused.run();
                    }
                })
                .setNeutralButton("查看全文", (dialog, which) -> openPolicy(activity))
                .setCancelable(false)
                .show();
    }

    /**
     * 在 APP 内打开隐私政策全文。
     *
     * <p>文档随 SDK 内置，直接读取展示，不跳转浏览器、不依赖网络。</p>
     */
    public static void openPolicy(Context context) {
        openDoc(context, PrivacyDocActivity.TYPE_PRIVACY_POLICY);
    }

    /**
     * 在 APP 内打开合规使用说明全文。
     */
    public static void openCompliance(Context context) {
        openDoc(context, PrivacyDocActivity.TYPE_COMPLIANCE);
    }

    private static void openDoc(Context context, int docType) {
        if (context == null) {
            return;
        }
        Intent intent = new Intent(context, PrivacyDocActivity.class);
        intent.putExtra(PrivacyDocActivity.EXTRA_DOC_TYPE, docType);
        if (!(context instanceof android.app.Activity)) {
            intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        }
        context.startActivity(intent);
    }
}
