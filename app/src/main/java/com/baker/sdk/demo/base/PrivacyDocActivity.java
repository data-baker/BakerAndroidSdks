package com.baker.sdk.demo.base;

import android.os.Bundle;
import android.text.TextUtils;
import android.view.Gravity;
import android.view.ViewGroup;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import com.databaker.voiceconvert.VoiceConvertPrivacyConfig;

/**
 * SDK 合规文档阅读页。
 *
 * <p>隐私政策加载标贝官网在线页面（地址由 SDK 提供）；
 * 合规使用说明读取随 SDK 内置的文本，离线可用。</p>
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
        if (type == TYPE_COMPLIANCE) {
            showTextDoc();
        } else {
            showPrivacyPolicy();
        }
    }

    /**
     * 隐私政策：加载官网在线页面，保证 APP 内展示的是最新发布版本。
     */
    private void showPrivacyPolicy() {
        setTitle("隐私政策");

        String url = VoiceConvertPrivacyConfig.getPrivacyPolicyUrl();
        if (TextUtils.isEmpty(url)) {
            Toast.makeText(this, "隐私政策地址不可用", Toast.LENGTH_SHORT).show();
            finish();
            return;
        }

        WebView webView = new WebView(this);
        webView.getSettings().setJavaScriptEnabled(false);
        webView.setWebViewClient(new WebViewClient());
        webView.loadUrl(url);

        setContentView(webView);
    }

    /**
     * 合规使用说明：读取随 SDK 内置的文本并滚动展示。
     */
    private void showTextDoc() {
        setTitle("合规使用说明");

        String content = VoiceConvertPrivacyConfig.getComplianceText(this);
        if (TextUtils.isEmpty(content)) {
            Toast.makeText(this, "文档内容读取失败", Toast.LENGTH_SHORT).show();
            finish();
            return;
        }

        TextView textView = new TextView(this);
        textView.setText(content);
        textView.setTextSize(14f);
        textView.setLineSpacing(6f, 1f);
        textView.setTextIsSelectable(true);
        int padding = (int) (16 * getResources().getDisplayMetrics().density);
        textView.setPadding(padding, padding, padding, padding);

        ScrollView scrollView = new ScrollView(this);
        scrollView.addView(textView, new ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));

        LinearLayout container = new LinearLayout(this);
        container.setOrientation(LinearLayout.VERTICAL);
        container.setGravity(Gravity.TOP);
        container.addView(scrollView, new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.MATCH_PARENT));

        setContentView(container);
    }
}