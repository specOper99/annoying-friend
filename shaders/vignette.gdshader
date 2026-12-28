shader_type canvas_item;
// Darker corners, so the eye stays on the stage.

uniform float strength = 0.42;
uniform vec3 tone : source_color = vec3(0.03, 0.02, 0.06);

void fragment() {
	vec2 p = (UV - 0.5) * vec2(1.75, 1.55);
	COLOR = vec4(tone, smoothstep(0.55, 1.35, length(p)) * strength);
}
