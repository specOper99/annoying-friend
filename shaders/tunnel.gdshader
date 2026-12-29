shader_type spatial;
// The wall of a tunnel, right behind the carriage. Only there from x to x,
// with a rim of dressed stone round the mouth at either end.
render_mode unshaded, shadows_disabled, fog_disabled;

uniform sampler2D picture : source_color, repeat_enable, filter_linear_mipmap;
uniform vec2 tile = vec2(16.0, 16.0);
uniform float gone = 0.0;
uniform float smear = 0.0;
uniform float foot = -1.6;
uniform vec2 tunnel = vec2(-999.0);

varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float deep = min(world.x - tunnel.x, tunnel.y - world.x); // how far inside
	if (deep < 0.0) {
		discard;
	}
	vec2 at = vec2(world.x / tile.x - gone, 1.0 - clamp((world.y - foot) / tile.y, 0.0, 0.99));
	vec3 c = vec3(0.0);
	for (int i = 0; i < 5; i++) {
		c += texture(picture, at + vec2(smear / tile.x * float(i) / 4.0, 0.0)).rgb;
	}
	c /= 5.0;
	// Blocks round the mouth, in the last of the sun
	float block = step(0.06, abs(fract(world.y / 0.9) - 0.5)) * 0.2 + 0.8;
	vec3 rim = vec3(0.42, 0.24, 0.27) * block * (0.85 + 0.3 * step(0.5, fract(world.y / 1.8)));
	c = mix(rim, c, smoothstep(0.85, 0.95, deep));
	ALBEDO = mix(c, vec3(0.012, 0.01, 0.025), smoothstep(5.0, 0.9, deep) * step(0.9, deep) * 0.75);
}
