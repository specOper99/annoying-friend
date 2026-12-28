shader_type spatial;
// The rooms are finished pictures: art/bake.py has already traced their light.
// This shows them as painted, and adds what has to happen live: the shadows of
// whoever walks about, lamps that flicker, and rooms going dark.
render_mode ambient_light_disabled, fog_disabled;

uniform sampler2D picture : filter_linear_mipmap_anisotropic; // stays in sRGB
uniform vec3 shade = vec3(1.0);
// How much of the picture a cast shadow takes away. Less blue: shadows are cool.
uniform vec3 shadow = vec3(0.0);
uniform vec4 spots_at[4]; // where a live light is, and how far it reaches
uniform vec3 spots_color[4];
uniform bool film = false; // lifts the mid-tones, for pictures baked darker
instance uniform float lit = 0.0; // what you are about to use lights up a little

varying vec3 world;
varying vec3 taken;

vec3 to_linear(vec3 c) { // the way the renderer does it
	return c * (c * (c * 0.305306011 + 0.682171111) + 0.012522878);
}

vec3 to_srgb(vec3 c) {
	return max(1.055 * pow(max(c, vec3(0.0)), vec3(0.416666)) - 0.055, vec3(0.0));
}

// Godot's own filmic curve, for white at 1.
vec3 filmic(vec3 x) {
	vec3 y = (x * (0.88 * x + 0.06) + 0.002) / (x * (0.88 * x + 0.6) + 0.06) - 0.0333333;
	return y / 0.5783549;
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 c = texture(picture, UV).rgb * shade;
	if (film) {
		c = to_srgb(clamp(filmic(to_linear(c)), vec3(0.0), vec3(1.0)));
	}
	for (int i = 0; i < 4; i++) {
		if (spots_at[i].w > 0.0) {
			float near = 1.0 - smoothstep(0.0, spots_at[i].w, distance(world, spots_at[i].xyz));
			c += (c + 0.04) * spots_color[i] * near;
		}
	}
	c = min(c + (c * 0.35 + 0.03) * lit, vec3(1.0));
	// This renderer adds its passes up in sRGB, so the picture is split there:
	// one share is always seen, the other only where the light gets through.
	taken = c * shadow;
	c -= taken;
	EMISSION = c + 0.028 * exp(-9.0 * c); // it would swallow the darkest tones
	ALBEDO = vec3(0.0);
	ROUGHNESS = 1.0;
}

void light() {
	SPECULAR_LIGHT += pow((taken + 0.055) / 1.055, vec3(2.4)) * ATTENUATION;
}
