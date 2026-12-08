import pygame
import pygame.joystick
import orbiting_circles
import input_test
import sys

pygame.init()

pygame.display.set_caption("Arcade Sample")

screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
clock = pygame.time.Clock()
deltaTime = 0

fps_limit = 60

BG_COLOR = (250,) * 3
FG_COLOR = (25,) * 3

font = pygame.font.SysFont("FreeSans", 18)
debug_font = pygame.font.SysFont("FreeSans", 30)
hint_font = pygame.font.SysFont("FreeSans", 10)

show_debug_info = False
show_input_test = False

JOYSTICK_DEADZONE = 0.2

# pygame numbers buttons from 0, so these are one less than in the joystick manual
BUTTON_SELECT = 8 # Button 9
BUTTON_START = 9 # Button 10
BUTTON_R3 = 11 # Button 12

# Buttons 9-12 (Select, Start, L3, R3) don't regenerate the circles
SYSTEM_BUTTONS = range(8, 12)

# Joystick objects must be kept alive to keep receiving their input
joysticks: dict[int, pygame.joystick.JoystickType] = {}

def show_control_hint(screen: pygame.Surface, text: str, disabled: bool, **placement_flags) -> pygame.Rect:
	control_hint_text = hint_font.render(text, True, FG_COLOR)
	if disabled: control_hint_text.set_alpha(128)
	control_hint_rect = control_hint_text.get_rect(**placement_flags)
	screen.blit(control_hint_text, control_hint_rect)
	return control_hint_rect

def quit():
	pygame.quit()
	sys.exit()
	
def setup():
	orbiting_circles.generate_circles()

def frameloop():
	global show_debug_info, show_input_test
	
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			quit()
			
		if event.type == pygame.JOYDEVICEADDED:
			joy = pygame.joystick.Joystick(event.device_index)
			joysticks[joy.get_instance_id()] = joy

		if event.type == pygame.JOYDEVICEREMOVED:
			joysticks.pop(event.instance_id, None)

		if event.type == pygame.JOYBUTTONDOWN:
			# Ignored on the input test screen so that R3 can be tested there
			if event.button == BUTTON_R3 and not show_input_test:
				quit()
			
			if event.button not in SYSTEM_BUTTONS and not show_input_test:
				orbiting_circles.generate_circles()

			# Toggle when one of Select/Start is pressed while the other is held
			if event.button in (BUTTON_SELECT, BUTTON_START):
				joy = joysticks.get(event.instance_id)
				other = BUTTON_START if event.button == BUTTON_SELECT else BUTTON_SELECT
				if joy and joy.get_numbuttons() > other and joy.get_button(other):
					show_input_test = not show_input_test

		if event.type == pygame.KEYDOWN:
			if event.key == pygame.K_ESCAPE:
				quit()
				
			if event.key == pygame.K_TAB:
				show_input_test = not show_input_test
				
			if event.key == pygame.K_F3:
				show_debug_info = not show_debug_info
				
			if event.key == pygame.K_SPACE:
				orbiting_circles.generate_circles()
	
	screen.fill(BG_COLOR)
	
	if show_input_test:
		show_control_hint(screen, "Press Select + Start or Tab to go back, Esc to exit", False, topleft=(5, 5))
		input_test.draw(screen, list(joysticks.values()), debug_font, FG_COLOR, top=40)
		return
	
	keys = pygame.key.get_pressed()
	
	push = pygame.math.Vector2()
	
	if keys[pygame.K_UP]: push.y -= 1
	if keys[pygame.K_DOWN]: push.y += 1
	if keys[pygame.K_RIGHT]: push.x += 1
	if keys[pygame.K_LEFT]: push.x -= 1
	
	if push.length() > 0: push.normalize_ip()
	
	for joy in joysticks.values():
		joy_push = pygame.math.Vector2()

		# Analog stick (or digital stick reported as axes)
		if joy.get_numaxes() >= 2:
			axis = pygame.math.Vector2(joy.get_axis(0), joy.get_axis(1))
			if axis.length() > JOYSTICK_DEADZONE:
				joy_push += axis

		# D-pad / hat (hat y is positive-up, so flip it to match screen coords)
		for i in range(joy.get_numhats()):
			hat_x, hat_y = joy.get_hat(i)
			joy_push += pygame.math.Vector2(hat_x, -hat_y)

		# Limit each joystick on its own so that multiple joysticks stack
		if joy_push.length() > 1: joy_push.scale_to_length(1)

		push += joy_push

	push *= 300

	regenerate_held = keys[pygame.K_SPACE] or any(
		joy.get_button(i)
		for joy in joysticks.values()
		for i in range(joy.get_numbuttons())
		if i not in SYSTEM_BUTTONS
	)
	
	orbiting_circles.push_circles(push)
	
	orbiting_circles.draw(screen, deltaTime)
	
	show_control_hint(screen, "Press any arcade button or spacebar to regenerate circles", regenerate_held, topright=(1920 - 5, 5))

	show_control_hint(screen, "SELECT + START to use input debugger", False, bottomright=(screen.get_width() - 5, screen.get_height() - 5))
	
	debug_hint_rect = show_control_hint(screen, f"Press F3 to {'hide' if show_debug_info else 'show'} debug info", keys[pygame.K_F3], topleft=(5, 5))
	
	if show_debug_info:
		debug_info_content = f"""Debug info:
Joysticks detected: {pygame.joystick.get_count()}
Push: ({push.x:.0f}, {push.y:.0f})
Delta time: {deltaTime:.3f}
FPS: {1 / deltaTime:.1f}
"""

		y = debug_hint_rect.bottom + 5
		for line in debug_info_content.split('\n'):
			text_surface = font.render(line, True, FG_COLOR)
			text_rect = text_surface.get_rect(topleft=(5, y))
			screen.blit(text_surface, text_rect)
			y += text_rect.height + 5

def main():	
	print("By Alfred Roy Manongsong @ CSUEB 2026")
	
	global deltaTime
	
	setup()
	
	while True:
		frameloop()
		pygame.display.flip()
		deltaTime = clock.tick(fps_limit) / 1000

if __name__ == "__main__":
	main()
