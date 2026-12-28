shader_type spatial;
// A slowly turning dashed ring on the floor, for a spot with nothing on it yet.
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;

uniform vec4 tone : source_color = vec4(1.0, 0.86, 0.5, 1.0);

void fragment() {
	vec2 p = (UV - 0.5) * 2.0;
	float d = length(p);
	float turn = atan(p.y, p.x) / 6.28318 * 14.0 + TIME * 0.8;
	float dash = smoothstep(0.12, 0.2, abs(fract(turn) - 0.5));
	float line = smoothstep(0.8, 0.84, d) * (1.0 - smoothstep(0.92, 0.96, d));
	ALBEDO = tone.rgb;
	ALPHA = (line * dash + (1.0 - smoothstep(0.0, 0.85, d)) * 0.12) * tone.a;
}
