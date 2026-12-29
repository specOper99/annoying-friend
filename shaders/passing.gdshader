shader_type spatial;
// A strip of country that goes by: it repeats sideways, further off it is
// slower, and it is smeared a little by the speed.
render_mode unshaded, shadows_disabled, fog_disabled, cull_disabled;

uniform sampler2D picture : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec2 tile = vec2(40.0, 12.0); // metres that the picture covers
uniform float gone = 0.0; // how far it has moved, in pictures
uniform float smear = 0.0; // metres that go by while the shutter is open
uniform vec2 tunnel = vec2(-999.0); // it is dark from x to x
uniform bool ground = false; // lies flat, and tunnels only darken it
uniform vec3 tone = vec3(1.0);

varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 at = vec2(world.x / tile.x - gone, clamp(UV.y, 0.004, 0.996)); // it must not repeat upwards
	if (ground) {
		at.y = clamp((world.z + 4.0) / tile.y, 0.004, 0.996);
	}
	vec4 c = vec4(0.0);
	for (int i = 0; i < 3; i++) {
		vec4 one = texture(picture, at + vec2(smear / tile.x * float(i) / 2.0, 0.0));
		c += vec4(one.rgb * one.a, one.a);
	}
	c = vec4(c.rgb / max(c.a, 0.001), c.a / 3.0);
	float dark = smoothstep(tunnel.x, tunnel.x + 1.2, world.x) * (1.0 - smoothstep(tunnel.y - 1.2, tunnel.y, world.x));
	ALBEDO = c.rgb * tone * (ground ? mix(vec3(1.0), vec3(0.17, 0.17, 0.27), dark) : vec3(1.0));
	ALPHA = c.a;
}
