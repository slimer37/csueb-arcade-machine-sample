import pygame

PLAYER_COUNT = 2

# Keyed by the button number in the joystick manual
BUTTON_NAMES = {
	1: "Square",
	2: "X",
	3: "Circle",
	4: "Triangle",
	5: "L1",
	6: "R1",
	7: "L2",
	8: "R2",
	9: "Select",
	10: "Start",
	11: "L3",
	12: "R3",
}

def describe_joystick(joy: pygame.joystick.JoystickType) -> list[str]:
	lines = [joy.get_name()]

	for i in range(joy.get_numaxes()):
		lines.append(f"   Axis {i}: {joy.get_axis(i):+.2f}")

	lines.append("")
	lines.append("Buttons:")

	for i in range(joy.get_numbuttons()):
		number = i + 1
		label = f"{BUTTON_NAMES[number]} ({number})" if number in BUTTON_NAMES else f"Button {number}"
		lines.append(f"   {label}: {'PRESSED' if joy.get_button(i) else '-'}")

	return lines

def draw(screen: pygame.Surface, joysticks: list[pygame.joystick.JoystickType], font: pygame.font.Font, color: tuple, top: int):
	exit_text = font.render("SELECT + START to return to circles or exit", True, color)
	screen.blit(exit_text, exit_text.get_rect(midbottom=(screen.get_width() // 2, screen.get_height() - 20)))

	# Always show both players, plus any extra devices that are connected
	column_count = max(PLAYER_COUNT, len(joysticks))
	column_width = screen.get_width() // column_count

	for column in range(column_count):
		lines = [f"Joystick {column + 1}"]

		if column < len(joysticks):
			lines += describe_joystick(joysticks[column])
		else:
			lines.append("Not connected")

		# Joystick 1 goes on the right and Joystick 2 on the left
		position = 1 - column if column < PLAYER_COUNT else column
		x = position * column_width + 40
		y = top
		for line in lines:
			text_surface = font.render(line, True, color)
			screen.blit(text_surface, (x, y))
			y += text_surface.get_height() + 5
