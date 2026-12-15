package com.databaker.voiceconvert;

import android.content.Context;
import android.util.Log;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;

/**
 * 声音转换 SDK 隐私合规配置。
 *
 * <p>接入方须在 APP 用户点击同意《标贝声音转换 SDK 隐私政策》之后，
 * 调用 {@link #setPrivacyPolicyAgreed(boolean)} 传入 {@code true}，
 * 否则 SDK 会拒绝初始化，也不会进行任何音频采集与网络请求。</p>
 *
 * <p>隐私政策与合规使用说明以文本资源形式随 SDK 内置，接入方可直接读取并在
 * APP 内展示，无需依赖网络：</p>
 * <pre>
 * // 在隐私政策弹窗或详情页中展示
 * String policy = VoiceConvertPrivacyConfig.getPrivacyPolicyText(this);
 * tvContent.setText(policy);
 * </pre>
 *
 * @author 标贝科技
 */
public final class VoiceConvertPrivacyConfig {

    private static final String TAG = "VoiceConvertPrivacy";

    /**
     * 隐私政策文本资源名（随 SDK 内置）。
     */
    private static final String RAW_PRIVACY_POLICY = "voiceconvert_privacy_policy";

    /**
     * 合规使用说明文本资源名（随 SDK 内置）。
     */
    private static final String RAW_COMPLIANCE = "voiceconvert_compliance";

    /**
     * 用户是否已同意隐私政策。默认 false，即默认不允许处理任何个人信息。
     */
    private static volatile boolean sPrivacyPolicyAgreed = false;

    private VoiceConvertPrivacyConfig() {
    }

    /**
     * 设置用户是否已同意隐私政策。
     *
     * <p>本方法不是"授权开关"，而是对用户真实意思表示的同步：
     * 用户点击"同意"后传入 true；用户拒绝或撤回同意时传入 false，
     * SDK 将立即停止后续的采集与请求。</p>
     *
     * @param agreed 用户是否已同意隐私政策
     */
    public static void setPrivacyPolicyAgreed(boolean agreed) {
        sPrivacyPolicyAgreed = agreed;
    }

    /**
     * 查询用户是否已同意隐私政策。
     *
     * @return true 表示已同意，SDK 可以正常处理个人信息
     */
    public static boolean isPrivacyPolicyAgreed() {
        return sPrivacyPolicyAgreed;
    }

    /**
     * 读取内置的 SDK 隐私政策全文。
     *
     * <p>文本随 SDK 一起打包，离线可用，接入方可直接在 APP 内展示。</p>
     *
     * @param context 上下文
     * @return 隐私政策全文；读取失败返回空字符串
     */
    public static String getPrivacyPolicyText(Context context) {
        return readRawText(context, RAW_PRIVACY_POLICY);
    }

    /**
     * 读取内置的 SDK 合规使用说明全文。
     *
     * @param context 上下文
     * @return 合规使用说明全文；读取失败返回空字符串
     */
    public static String getComplianceText(Context context) {
        return readRawText(context, RAW_COMPLIANCE);
    }

    private static String readRawText(Context context, String rawName) {
        if (context == null) {
            return "";
        }
        InputStream inputStream = null;
        ByteArrayOutputStream outputStream = null;
        try {
            int resId = context.getResources().getIdentifier(
                    rawName, "raw", context.getPackageName());
            if (resId == 0) {
                //资源不在宿主包名下时，回退到 SDK 自身包名
                resId = context.getResources().getIdentifier(
                        rawName, "raw", "com.databaker.voiceconvert");
            }
            if (resId == 0) {
                Log.w(TAG, "raw resource not found: " + rawName);
                return "";
            }
            inputStream = context.getResources().openRawResource(resId);
            outputStream = new ByteArrayOutputStream();
            byte[] buffer = new byte[4096];
            int len;
            while ((len = inputStream.read(buffer)) != -1) {
                outputStream.write(buffer, 0, len);
            }
            return outputStream.toString("UTF-8");
        } catch (Exception e) {
            Log.w(TAG, "read raw text failed: " + rawName + ", " + e.getMessage());
            return "";
        } finally {
            try {
                if (outputStream != null) {
                    outputStream.close();
                }
            } catch (Exception ignored) {
            }
            try {
                if (inputStream != null) {
                    inputStream.close();
                }
            } catch (Exception ignored) {
            }
        }
    }
}