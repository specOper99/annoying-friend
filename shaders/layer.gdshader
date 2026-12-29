shader_type spatial;
// A picture with clear parts that stands behind or in front of a set: trees,
// rooftops, long grass. art/vista.py has already lit it. What grows sways.
render_mode unshaded, shadows_disabled, fog_disabled, cull_disabled, depth_draw_never;

uniform sampler2D picture : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 size = vec2(20.0, 8.0); // metres
uniform float sway = 0.0; // metres, at the top
uniform bool hangs = false; // leaves on a branch: all of it moves
uniform float flicker = 0.0; // windows and lamps, the brightest parts

void fragment() {
	vec2 at = UV;
	if (sway > 0.0) {
		vec2 spot = UV * size;
		float up = hangs ? 1.0 : (1.0 - UV.y) * (1.0 - UV.y);
		float gust = 0.55 + 0.45 * sin(TIME * 0.37 + spot.x * 0.21);
		float slow = sin(TIME * 0.9 + spot.x * 0.8) * 0.6;
		float quick = sin(TIME * 2.3 + spot.x * 3.1 + spot.y * 2.3) * 0.28 + sin(TIME * 3.7 + spot.x * 7.0 - spot.y * 5.0) * 0.12;
		at += vec2(slow + quick, quick * (hangs ? 0.7 : 0.1)) * sway * up * gust / size;
	}
	vec4 c = texture(picture, at);
	if (flicker > 0.0) {
		vec2 cell = floor(UV * size * 2.0);
		float dice = fract(sin(dot(cell, vec2(12.99, 78.23))) * 43758.5);
		float bright = smoothstep(0.62, 0.9, c.r) * smoothstep(0.1, 0.35, c.r - c.b);
		c.rgb *= 1.0 - bright * flicker * step(0.93, dice) * (0.5 + 0.5 * sin(TIME * (1.0 + dice * 3.0) + dice * 90.0));
	}
	ALBEDO = c.rgb;
	ALPHA = c.a;
}
