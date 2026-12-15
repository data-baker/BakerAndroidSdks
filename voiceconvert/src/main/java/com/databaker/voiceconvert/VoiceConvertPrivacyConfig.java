package com.databaker.voiceconvert;

/**
 * 声音转换 SDK 隐私合规配置。
 *
 * <p>接入方须在 APP 用户点击同意《标贝声音转换 SDK 隐私政策》之后，
 * 调用 {@link #setPrivacyPolicyAgreed(boolean)} 传入 {@code true}，
 * 否则 SDK 会拒绝初始化，也不会进行任何音频采集与网络请求。</p>
 *
 * <p>合规调用时序见接入文档《合规使用说明》第二章。</p>
 *
 * @author 标贝科技
 */
public final class VoiceConvertPrivacyConfig {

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
     * 隐私政策在线地址，接入方须在 APP 隐私政策中向用户展示该链接。
     */
    public static final String PRIVACY_POLICY_URL =
            "https://www.data-baker.com/sdk_privacy_policy.html";

    /**
     * 合规使用说明在线地址，供接入方与监管方查阅。
     */
    public static final String COMPLIANCE_DOC_URL =
            "https://www.data-baker.com/sdk_compliance.html";
}