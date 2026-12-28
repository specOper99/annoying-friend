shader_type spatial;
// Where Baz can see you: a patch of light on the floor in front of him, with a
// sweep running along it and a clear edge where it stops.
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;

uniform vec4 tone : source_color = vec4(1.0, 0.86, 0.35, 1.0);
uniform float long = 5.0; // in metres

void fragment() {
	float along = UV.x * long;
	float across = abs(UV.y - 0.5) * 2.0;
	float spread = mix(0.25, 1.0, smoothstep(0.0, 1.6, along)); // opens out from his feet
	float inside = 1.0 - smoothstep(spread * 0.82, spread, across);
	float sweep = smoothstep(0.0, 1.0, fract(along * 0.55 - TIME * 0.7)) * 0.16;
	float end = smoothstep(long - 0.1, long - 0.04, along) * 0.5;
	ALBEDO = tone.rgb;
	ALPHA = inside * (0.24 + sweep + end) * tone.a;
}
