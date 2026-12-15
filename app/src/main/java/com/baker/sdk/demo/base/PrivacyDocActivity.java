package com.baker.sdk.demo.base;

import android.os.Bundle;
import android.text.TextUtils;
import android.view.Gravity;
import android.view.ViewGroup;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import com.databaker.voiceconvert.VoiceConvertPrivacyConfig;

/**
 * SDK 隐私政策 / 合规使用说明阅读页。
 *
 * <p>文档内容随 SDK 内置（voiceconvert AAR 的 raw 资源），
 * 在 APP 内直接展示，不依赖网络、不跳转浏览器。</p>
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
        String content;
        if (type == TYPE_COMPLIANCE) {
            title = "合规使用说明";
            content = VoiceConvertPrivacyConfig.getComplianceText(this);
        } else {
            title = "隐私政策";
            content = VoiceConvertPrivacyConfig.getPrivacyPolicyText(this);
        }
        setTitle(title);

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
