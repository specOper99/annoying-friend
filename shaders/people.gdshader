shader_type spatial;
// People and pets. art/people.py paints them with soft shade in the creases;
// this adds what each stuff does with a lamp: skin glows a little where the
// light runs out, wool catches it at the edges, hair and shoes shine.
render_mode fog_disabled;

uniform sampler2D picture : source_color, filter_linear_mipmap_anisotropic;
// Which way the threads lean (red, green) and how dull they are (blue)
uniform sampler2D relief : hint_default_black, filter_linear_mipmap_anisotropic;
uniform bool has_relief = false;
uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 glow : source_color = vec3(0.0);
uniform float flesh = 0.0; // 1 for skin
uniform float strands = 0.0; // 1 for hair
uniform vec3 bounce : source_color = vec3(0.4, 0.29, 0.24); // off the floor
uniform vec3 edge : source_color = vec3(0.75, 0.72, 0.85);

varying vec3 locks; // which way the hair falls

void vertex() {
	locks = normalize((MODELVIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
}

void fragment() {
	vec4 paint = texture(picture, UV);
	ALBEDO = paint.rgb * tint;
	ROUGHNESS = 0.85;
	if (has_relief) {
		vec3 feel = texture(relief, UV).rgb;
		vec2 lean = feel.rg * 2.0 - 1.0;
		vec3 bent = vec3(lean, sqrt(max(0.0, 1.0 - dot(lean, lean))));
		NORMAL = normalize(TANGENT * bent.x + BINORMAL * bent.y + NORMAL * bent.z);
		ROUGHNESS = clamp(feel.b, 0.2, 1.0);
	}
	vec3 sky = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
	float high = dot(NORMAL, sky) * 0.5 + 0.5;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	// The room lights him from above, the floor from below.
	AO = 0.62 + 0.38 * high;
	// Fluff at the edge of cloth, warmth at the edge of skin
	vec3 fuzz = edge * (0.25 + 0.75 * high) * rim * mix(0.32, 0.2, flesh) * (0.25 + 0.75 * ALBEDO);
	EMISSION = ALBEDO * bounce * (1.0 - high) + fuzz + glow;
	SPECULAR = 0.0;
}

void light() {
	float n = dot(NORMAL, LIGHT);
	// Red light travels furthest under the skin.
	vec3 wrap = mix(vec3(0.12), vec3(0.3, 0.19, 0.15), flesh);
	vec3 lit = clamp((vec3(n) + wrap) / (1.0 + wrap), 0.0, 1.0);
	DIFFUSE_LIGHT += lit * mix(1.0, 0.88, flesh) * ATTENUATION * LIGHT_COLOR / PI;
	vec3 h = normalize(LIGHT + VIEW);
	float tight = exp2(9.0 - 7.5 * ROUGHNESS);
	float shine = pow(max(dot(NORMAL, h), 0.0), tight) * (1.0 - ROUGHNESS) * mix(0.8, 0.12, flesh);
	// Skin has a soft sheen on nose and cheeks
	shine += flesh * 0.07 * pow(max(dot(NORMAL, h), 0.0), 14.0);
	// Hair shines in a band across the locks
	float across = dot(locks, h);
	shine += strands * 0.13 * pow(sqrt(max(0.0, 1.0 - across * across)), 40.0) * clamp(n + 0.3, 0.0, 1.0);
	SPECULAR_LIGHT += shine * clamp(n * 4.0 + 0.5, 0.0, 1.0) * ATTENUATION * LIGHT_COLOR / PI;
}
