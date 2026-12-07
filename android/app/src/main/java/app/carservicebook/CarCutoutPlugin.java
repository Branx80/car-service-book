package app.carservicebook;

import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.util.Base64;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.google.android.gms.common.moduleinstall.ModuleInstall;
import com.google.android.gms.common.moduleinstall.ModuleInstallRequest;
import com.google.mlkit.vision.common.InputImage;
import com.google.mlkit.vision.segmentation.subject.SubjectSegmentation;
import com.google.mlkit.vision.segmentation.subject.SubjectSegmenter;
import com.google.mlkit.vision.segmentation.subject.SubjectSegmenterOptions;
import java.io.ByteArrayOutputStream;
import java.nio.FloatBuffer;

/**
 * Uklanjanje pozadine sa slike auta pomoću Google ML Kit (radi na telefonu, besplatno).
 * Vraća masku (PNG gde je providnost = verovatnoća da je piksel deo auta).
 */
@CapacitorPlugin(name = "CarCutout")
public class CarCutoutPlugin extends Plugin {

    private SubjectSegmenter newSegmenter() {
        return SubjectSegmentation.getClient(new SubjectSegmenterOptions.Builder().enableForegroundConfidenceMask().build());
    }

    @Override
    public void load() {
        // model se skida preko Google Play usluga; zatraži ga odmah da bude spreman kad zatreba
        try {
            ModuleInstall.getClient(getContext()).installModules(ModuleInstallRequest.newBuilder().addApi(newSegmenter()).build());
        } catch (Exception ignored) {}
    }

    @PluginMethod
    public void mask(PluginCall call) {
        String data = call.getString("image");
        if (data == null) { call.reject("image missing"); return; }
        int comma = data.indexOf(',');
        if (comma >= 0) data = data.substring(comma + 1);
        final Bitmap bmp;
        try {
            byte[] bytes = Base64.decode(data, Base64.DEFAULT);
            bmp = BitmapFactory.decodeByteArray(bytes, 0, bytes.length);
        } catch (Exception e) { call.reject("decode failed: " + e.getMessage()); return; }
        if (bmp == null) { call.reject("decode failed"); return; }
        final SubjectSegmenter seg = newSegmenter();
        seg.process(InputImage.fromBitmap(bmp, 0))
            .addOnSuccessListener(result -> {
                try {
                    FloatBuffer m = result.getForegroundConfidenceMask();
                    int w = bmp.getWidth(), h = bmp.getHeight();
                    int[] px = new int[w * h];
                    m.rewind();
                    for (int i = 0; i < w * h; i++) {
                        int a = Math.round(Math.max(0f, Math.min(1f, m.get())) * 255f);
                        px[i] = a << 24;
                    }
                    Bitmap out = Bitmap.createBitmap(px, w, h, Bitmap.Config.ARGB_8888);
                    ByteArrayOutputStream bos = new ByteArrayOutputStream();
                    out.compress(Bitmap.CompressFormat.PNG, 100, bos);
                    JSObject ret = new JSObject();
                    ret.put("mask", "data:image/png;base64," + Base64.encodeToString(bos.toByteArray(), Base64.NO_WRAP));
                    ret.put("width", w);
                    ret.put("height", h);
                    call.resolve(ret);
                } catch (Exception e) {
                    call.reject("mask failed: " + e.getMessage());
                } finally {
                    seg.close();
                }
            })
            .addOnFailureListener(e -> { seg.close(); call.reject("segmentation failed: " + e.getMessage()); });
    }
}
