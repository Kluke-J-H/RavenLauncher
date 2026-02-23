def hex_to_rgb(hex_code):
    hex_code = hex_code.lstrip('#')
    return tuple(int(hex_code[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return '#{:02x}{:02x}{:02x}'.format(int(rgb[0]), int(rgb[1]), int(rgb[2])).upper()


def generate_gradient(start_hex, end_hex, steps):
    start_rgb = hex_to_rgb(start_hex)
    end_rgb = hex_to_rgb(end_hex)

    gradient = []
    for i in range(steps):
        ratio = i / (steps - 1)
        r = start_rgb[0] + (end_rgb[0] - start_rgb[0]) * ratio
        g = start_rgb[1] + (end_rgb[1] - start_rgb[1]) * ratio
        b = start_rgb[2] + (end_rgb[2] - start_rgb[2]) * ratio

        gradient.append(rgb_to_hex((r, g, b)))

    return gradient


# Configuration
start_color = "#9412E5"
end_color = "#1243E5"
number_of_steps = 7

# Execution
smooth_gradient = generate_gradient(start_color, end_color, number_of_steps)

print(f"Generated {number_of_steps} steps:")
print(smooth_gradient)