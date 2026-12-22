#version 300 es
// Old CRT screen. No `time` uniform on purpose: an animated shader would redraw
// the whole screen constantly and drain the battery.
precision highp float;
in vec2 v_texcoord;
uniform sampler2D tex;
layout(location = 0) out vec4 fragColor;

void main() {
    // Slight bulge
    vec2 p = v_texcoord * 2.0 - 1.0;
    p *= 1.0 + 0.025 * vec2(p.y * p.y, p.x * p.x);
    vec2 uv = p * 0.5 + 0.5;
    if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) {
        fragColor = vec4(0.0, 0.0, 0.0, 1.0);
        return;
    }
    // Color fringing, scanlines, dark corners
    vec3 c = vec3(texture(tex, uv + vec2(0.0007, 0.0)).r,
                  texture(tex, uv).g,
                  texture(tex, uv - vec2(0.0007, 0.0)).b);
    c *= 0.86 + 0.14 * sin(gl_FragCoord.y * 2.0943951);
    c *= 1.0 - 0.22 * dot(p, p) * 0.5;
    fragColor = vec4(c * 1.12, 1.0);
}
