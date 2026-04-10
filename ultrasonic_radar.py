import pygame
import math
import sys
import serial

# serial port connection
try:
    ser = serial.Serial('COM5', 9600, timeout=0.1)
    print("Connection established!")
except:
    print("ERROR: check COM port!")
    ser = None

pygame.init()

# dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
CENTER_X, CENTER_Y = SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50
SCALE = 25
DISTANCE_LIMITS = [3, 6, 10, 14]
VISUAL_AREA = 14

# dictionary used to store detected objects
detected_objects = {}

# used for temporary object detection
temp_points = []
current_angle = 0

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
font = pygame.font.SysFont("Consolas", 18)
clock = pygame.time.Clock()

def polar_to_cartesian(angle, distance):
    dist_px = distance * SCALE
    x = CENTER_X + int(dist_px * math.cos(math.radians(180 - angle)))
    y = CENTER_Y - int(dist_px * math.sin(math.radians(180 - angle)))
    return x, y

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    if ser and ser.in_waiting > 0:
        try:
            # converts received serial bytes into a string that Python can process
            # only bytes are transmitted over the serial port
            line = ser.readline().decode('utf-8', errors='ignore').strip()

            if "," in line:
                parts = line.split(",")
                angle = int(float(parts[0]))  # angle precision is 1 degree
                dist = float(parts[1])
                current_angle = angle

                if 0 < dist <= VISUAL_AREA:
                    temp_points.append((angle, dist))
                else:
                    # if more than 3 readings exist, consider it a detected object
                    if len(temp_points) >= 3:
                        avg_angle = sum(p[0] for p in temp_points) / len(temp_points)
                        avg_dist = sum(p[1] for p in temp_points) / len(temp_points)

                        # generate an object ID and store it in the dictionary
                        object_id = round(avg_angle / 10) * 10
                        detected_objects[object_id] = {
                            'angle': avg_angle,
                            'dist': avg_dist
                        }
                        temp_points = []

                    # if fewer than 3 readings exist, treat as noise
                    elif len(temp_points) < 3:
                        temp_points = []

        except:
            pass

    screen.fill((0, 15, 0))

    # draw background distance circles
    for cm in DISTANCE_LIMITS:
        radius = cm * SCALE
        pygame.draw.circle(screen, (0, 80, 0), (CENTER_X, CENTER_Y), radius, 4)
        lbl = font.render(f"{cm}cm", True, (0, 120, 0))
        screen.blit(lbl, (CENTER_X + radius + 2, CENTER_Y - 20))

    # draw detected objects
    for obj_id in list(detected_objects.keys()):
        obj = detected_objects[obj_id]

        if abs(current_angle - obj['angle']) < 5:
            pass

        if abs(current_angle - obj['angle']) > 90:
            del detected_objects[obj_id]
            continue

        px, py = polar_to_cartesian(obj['angle'], obj['dist'])

        pygame.draw.circle(screen, (255, 0, 0), (px, py), 12)
        pygame.draw.circle(screen, (255, 255, 255), (px, py), 12, 2)

        txt = font.render(f"{obj['dist']:.1f}cm", True, (255, 255, 255))
        screen.blit(txt, (px - 20, py + 15))

    scan_x, scan_y = polar_to_cartesian(current_angle, 14)
    pygame.draw.line(screen, (0, 255, 0),
                     (CENTER_X, CENTER_Y),
                     (scan_x, scan_y), 3)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()