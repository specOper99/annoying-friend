shader_type spatial;
// Rain on a sheet hung in the world. It keeps out of the open rooms.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;

uniform vec4 dry = vec4(-0.3, 20.4, -0.3, 9.0); // from x, to x, from y, to y
uniform vec3 tone : source_color = vec3(0.62, 0.74, 1.0);
uniform float speed = 1.0;
uniform float strength = 0.3;
uniform float density = 5.0;

varying vec3 world;

float dice(float n) {
	return fract(sin(n * 91.345) * 47453.5453);
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = vec2(world.x + world.y * 0.12, world.y) * vec2(density, 0.55);
	float lane = floor(p.x);
	float r = dice(lane);
	float fall = p.y * (0.7 + r * 0.6) + TIME * speed * (4.0 + 3.0 * r) + r * 17.0;
	float drop = fract(fall);
	float here = step(0.45, dice(lane + floor(fall) * 7.13));
	float line = smoothstep(0.42, 0.5, 0.5 - abs(fract(p.x) - 0.5 - (r - 0.5) * 0.6) + 0.0);
	float a = here * line * smoothstep(0.0, 0.3, drop) * (1.0 - smoothstep(0.3, 0.42, drop));
	bool inside = world.x > dry.x && world.x < dry.y && world.y > dry.z && world.y < dry.w;
	ALBEDO = tone * a * strength * (inside ? 0.0 : 1.0);
}
