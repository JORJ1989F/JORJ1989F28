shader_type spatial;
render_mode cull_back, depth_draw_opaque;
// One soft layer of plush. plush_limb.gd stacks several of these.
uniform float layer : hint_range(0.0, 1.0) = 0.0;
uniform float pile = 0.09;
uniform float strand_scale = 1.5;
uniform vec4 tint : source_color = vec4(1.0);
uniform sampler2D strands : repeat_enable, filter_linear_mipmap;

void vertex() {
	vec3 comb = vec3(0.0, -0.45, 0.25);
	comb -= dot(comb, NORMAL) * NORMAL;
	VERTEX += (NORMAL + comb * 0.3 * (0.6 + layer)) * pile * layer;
}

void fragment() {
	vec4 s = texture(strands, UV * strand_scale);
	if (layer > 0.0 && s.r < layer * 0.97) {
		discard;
	}
	ALBEDO = COLOR.rgb * tint.rgb * mix(0.6, 1.12, layer) * mix(0.86, 1.08, s.g);
	ROUGHNESS = 0.95;
}
