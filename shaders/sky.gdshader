shader_type spatial;
// The painted view behind everything. Water in it shimmers, nothing else moves.
render_mode unshaded, shadows_disabled, fog_disabled;

uniform sampler2D picture : source_color, filter_linear_mipmap;
uniform vec2 water = vec2(2.0, 2.0); // from and to, down the picture

void fragment() {
	vec2 at = UV;
	if (UV.y > water.x && UV.y < water.y) {
		float deep = (UV.y - water.x) / (water.y - water.x);
		at.x += sin(UV.y * 900.0 / (1.0 + deep * 3.0) + TIME * 1.7) * 0.0012 * (0.3 + deep);
		at.y += sin(UV.x * 140.0 + TIME * 1.1 + UV.y * 300.0) * 0.0009 * deep;
	}
	ALBEDO = texture(picture, at).rgb;
}
