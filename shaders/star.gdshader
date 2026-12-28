shader_type spatial;
// A four-pointed twinkle that always faces the camera and shines through props.
render_mode unshaded, blend_mix, depth_test_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform vec4 tone : source_color = vec4(1.0, 0.93, 0.7, 1.0);
uniform float phase = 0.0;

void vertex() {
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
}

void fragment() {
	vec2 p = (UV - 0.5) * 2.0;
	float beat = 0.5 + 0.5 * sin(TIME * 2.6 + phase);
	float a = 0.3 * sin(TIME * 0.9 + phase);
	p = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * p / (0.78 + 0.22 * beat);
	float d = length(p);
	float star = 1.0 - smoothstep(0.42, 0.5, pow(abs(p.x), 0.5) * 0.62 + pow(abs(p.y), 0.5) * 0.62);
	float glow = pow(max(0.0, 1.0 - d), 2.0) * (0.35 + 0.3 * beat);
	ALBEDO = mix(tone.rgb, vec3(1.0), star * 0.75);
	ALPHA = clamp(star + glow, 0.0, 1.0) * tone.a;
}
