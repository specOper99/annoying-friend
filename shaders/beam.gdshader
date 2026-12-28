shader_type spatial;
// Light you can see in the air: a cone under a lamp (kind 0), a round glow
// (kind 1).
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;

uniform vec3 tone : source_color = vec3(1.0, 0.75, 0.45);
uniform float strength = 0.2;
uniform int kind = 0;

void fragment() {
	float a;
	if (kind == 0) {
		float half_width = mix(0.1, 0.5, pow(UV.y, 0.85));
		float side = abs(UV.x - 0.5) / half_width;
		a = (1.0 - smoothstep(0.35, 1.0, side)) * pow(1.0 - UV.y, 1.4) * smoothstep(0.0, 0.04, UV.y);
		a *= 0.85 + 0.15 * sin(UV.x * 21.0 + TIME * 0.35) * sin(UV.x * 13.0 - TIME * 0.22);
	} else {
		float d = distance(UV, vec2(0.5)) * 2.0;
		a = pow(max(0.0, 1.0 - d), 2.2);
	}
	ALBEDO = tone * a * strength;
}
