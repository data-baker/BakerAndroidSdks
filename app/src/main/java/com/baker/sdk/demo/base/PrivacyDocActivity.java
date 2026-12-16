package com.baker.sdk.demo.base;

import android.os.Bundle;
import android.text.TextUtils;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;

import com.databaker.voiceconvert.VoiceConvertPrivacyConfig;

/**
 * SDK 合规文档阅读页。
 *
 * <p>隐私政策与合规使用说明均加载标贝官网在线页面，地址由 SDK 提供，
 * 保证用户看到的是最新发布版本。</p>
 *
 * @author 标贝科技
 */
public class PrivacyDocActivity extends BakerBaseActivity {

    public static final String EXTRA_DOC_TYPE = "extra_doc_type";
    public static final int TYPE_PRIVACY_POLICY = 1;
    public static final int TYPE_COMPLIANCE = 2;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        int type = getIntent().getIntExtra(EXTRA_DOC_TYPE, TYPE_PRIVACY_POLICY);
        String title;
        String url;
        if (type == TYPE_COMPLIANCE) {
            title = "合规使用说明";
            url = VoiceConvertPrivacyConfig.getComplianceUrl();
        } else {
            title = "隐私政策";
            url = VoiceConvertPrivacyConfig.getPrivacyPolicyUrl();
        }
        setTitle(title);

        if (TextUtils.isEmpty(url)) {
            Toast.makeText(this, "文档地址不可用", Toast.LENGTH_SHORT).show();
            finish();
            return;
        }

        WebView webView = new WebView(this);
        webView.getSettings().setJavaScriptEnabled(false);
        webView.setWebViewClient(new WebViewClient());
        webView.loadUrl(url);

        setContentView(webView);
    }
}