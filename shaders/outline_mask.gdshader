shader_type spatial;
// Draws nothing, but marks where a prop is, so that its outline stays outside.
render_mode unshaded, depth_draw_never, shadows_disabled, fog_disabled;
stencil_mode write, compare_always, 1;

void fragment() {
	ALPHA = 0.0;
}
