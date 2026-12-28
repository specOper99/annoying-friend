shader_type spatial;
// The bright edge round whatever you are about to use: its shape again, grown
// by a few pixels, wherever outline_mask.gdshader has not marked the prop itself.
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
stencil_mode read, compare_not_equal, 1;

uniform vec4 tone : source_color = vec4(1.0, 0.86, 0.5, 1.0);
uniform float width = 3.0; // in pixels

void vertex() {
	vec4 at = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	vec2 way = (PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xy * VIEWPORT_SIZE;
	at.xy += way / max(length(way), 0.0001) * width * 2.0 / VIEWPORT_SIZE * at.w;
	POSITION = at;
}

void fragment() {
	ALBEDO = tone.rgb;
	ALPHA = tone.a;
}
