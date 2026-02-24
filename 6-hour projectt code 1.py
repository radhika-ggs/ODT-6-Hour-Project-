#initialize
import machine
import neopixel
import time
import random

# Setup the 8-LED strip (Game Board)
strip = neopixel.NeoPixel(machine.Pin(26), 8)
# Setup the 16-LED ring (Scoreboard)
ring = neopixel.NeoPixel(machine.Pin(25), 16)
# Setup Buzzer
buzzer = machine.Pin(21, machine.Pin.OUT)

# Define the 8 Touch-capable pins. (2 didnt work)
touch_pins = [
    machine.TouchPad(machine.Pin(15)),  machine.TouchPad(machine.Pin(4)),
    machine.TouchPad(machine.Pin(13)), machine.TouchPad(machine.Pin(12)),
    machine.TouchPad(machine.Pin(14)), machine.TouchPad(machine.Pin(27)),
    machine.TouchPad(machine.Pin(33)), machine.TouchPad(machine.Pin(32)), 
]

# colors and convenience of code
BLUE  = (0, 0, 255)
GREEN = (0, 255, 0)
RED   = (255, 0, 0)
OFF   = (0, 0, 0)
TOUCH_THRESHOLD = 400 #we picked this after testing the touchpoints

# FAIL CASE FUNCTION
def fail_animation():
    buzzer.value(1)        # Turn buzzer on
    ring.fill(RED)         # Make the whole ring red
    ring.write()          
    time.sleep(1)          # Wait for 1 second
    buzzer.value(0)        # Turn buzzer off
    ring.fill(OFF)         # Clear the ring
    ring.write()

# GAME WORK FUNCTION
def play_game():
    rounds_won = 0         # winning round tracker
    ring.fill(OFF)         # Ensure scoreboard is clear at start
    ring.write()

    # The game continues until 4 rounds are completed (filling 16 ring LEDs)
    while rounds_won < 4:  #only conducts 4 rounds
        
        # DIFFICULTY RAMPING CALCULATION 
        # Starts at 3, increases to 7 max
        seq_len = 3 + rounds_won
        if seq_len > 7: seq_len = 7 #control to a sequence of 7 max
        
        # Starts at 0.9, decreases to ~0.4
        current_speed = 0.9 - (rounds_won * 0.15) 

        # Step 1: Create a FRESH sequence for this round
        current_sequence = []
        for x in range(seq_len):
            current_sequence.append(random.randint(0, 7)) #assigns random value to current sequence

        # Step 2: Display the sequence to the player
        for led_index in current_sequence:
            time.sleep(current_speed)        
            strip[led_index] = BLUE # Light up the specific LED in Blue
            strip.write() 
            time.sleep(current_speed) # How long the light stays on (ramps down over rounds)
            strip.fill(OFF)        # Turn off all LEDs on the strip
            strip.write()

        # Step 3: Wait for Player Iringut for each of the lights
        for correct_answer in current_sequence:
            strip.fill((100, 100, 100)) # Glow white (not too bright to save power)
            strip.write()
            time.sleep(0.9)            # Keep it bright for a split second
            strip.fill(OFF)
            strip.write()
            start_time = time.time() # Record start time for the timeout
            pressed = False
            # Loop until the player touches a pin or times out
            while not pressed:
                # waiting/idle
                # Flickers random LEDs with dim colors while waiting for player
                r_id = random.randint(0, 7)
                r_col = (random.randint(0,15), random.randint(0,15), random.randint(0,15))
                strip[r_id] = r_col
                strip.write()
                
                # Check if the player took longer than 10 seconds
                if (time.time() - start_time) > 10:
                    fail_animation()
                    return # Exit play_game() and restart from Round 1

                # Scan touch pads for a press input
                for i in range(8):
                    # A reading below the threshold means the pin was touched
                    if touch_pins[i].read() < TOUCH_THRESHOLD:
                        if i == correct_answer:
                            # CORRECT TOUCH
                            strip.fill(OFF)   # Clear the "waiting" colors
                            strip[i] = GREEN  # Flash the touched LED green
                            strip.write()
                            
                            #Wait until the player lets go of the pin
                            while touch_pins[i].read() < TOUCH_THRESHOLD:
                                time.sleep(0.01)
                                
                            strip.fill(OFF)   # Clear the green light
                            strip.write()
                            pressed = True    # Move to the next light in the sequence
                        else:
                            # WRONG TOUCH
                            fail_animation()
                            return # Restart the entire game

        # Step 4: Round Success logic (4 LEDs per round)
        rounds_won += 1
        
        # Calculate the starting LED for this round's chunk (0, 4, 8, 12)
        start_led = (rounds_won - 1) * 4
        
        # Light up 4 LEDs in a row
        ring[start_led] = GREEN
        ring[start_led + 1] = GREEN
        ring[start_led + 2] = GREEN
        ring[start_led + 3] = GREEN
        ring.write()    
        
        print("Round", rounds_won, "Complete! Progress: ", rounds_won * 4, "/16 LEDs")
        time.sleep(1)

    # VICTORY SEQUENCE 
    print("Victory!")
    for _ in range(5): # Flash the ring green 5 times and buzzer
        ring.fill(GREEN)
        buzzer.on()
        ring.write()
        time.sleep(0.2)
        ring.fill(OFF)
        ring.write()
        time.sleep(0.2)
        buzzer.off()
# 4. MAIN EXECUTION LOOP 
while True:
    play_game() # If the player wins or fails, the game starts over
