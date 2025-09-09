import tkinter as tk
import random
from tkinter import font
import time

#Main class for the Snake Game
class SnakeGame(tk.Tk):
    def __init__(self):
        super().__init__()

        #Get screen width and height
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        #Set the size of the window
        window_width = 900
        window_height = 700

        #Make the window in the center of the screen
        position_top = int((screen_height - window_height) / 2)
        position_left = int((screen_width - window_width) / 2)

        #Window size and position
        self.geometry(f'{window_width}x{window_height}+{position_left}+{position_top}')
        self.title("Snake Game")
        self.resizable(False, False)

        self.level = 1 #Start level
        self.score = 0 #Initial score
        self.cell_size = 20 #Size of cell in the game grid
        self.snake_direction = 'Right' #Initial direction for snake

        #Dynamic velocity
        self.min_speed = 40  #Fastest (smallest delay)
        self.max_speed = 130  #Slowest (initial delay)

        #Initial snake body parts (in coordinates)
        self.snake = [(100, 100), (80, 100), (60, 100)]

        #Set for food, speed, and list to store obstacle coordinates
        self.food = None
        self.food_type = None
        self.speed = 100
        self.obstacles = []

        self.configure(bg='black') #Black background color

        #Create different UI frames for different game screens
        self.main_menu_frame = tk.Frame(self, bg='black') #Main menu
        self.game_frame = tk.Frame(self, bg='black') #Main game
        self.game_over_frame = tk.Frame(self, bg='black') #Game over
        self.win_frame = tk.Frame(self, bg='black') #Game win

        #Top bar (length of snake, score, and level)
        self.create_top_bar()

        #Lower bar (timer)
        self.create_lower_bar()
        self.game_running = False

        self.last_speed_update_time = -1

        #Setup
        self.create_main_menu()
        self.show_frame(self.main_menu_frame)
        self.create_game_over_screen()
        self.create_win_screen()

    #Creates the top bar area (length of snake, score, and level)
    def create_top_bar(self):
        self.top_frame = tk.Frame(self, bg='black')
        self.top_frame.pack(fill="x", pady=(10, 0))

        self.top_bar = tk.Canvas(self.top_frame, width=900, height=40, bg="black", highlightthickness=0)
        self.top_bar.pack()

    #Creates the main menu screen layout
    def create_main_menu(self):
        #Title
        title_font = font.Font(family="Comic Sans MS", size=40, weight="bold")
        title = tk.Label(self.main_menu_frame, text="SNAKE GAME", fg='white', bg='black', font=title_font)
        title.pack(pady=(60, 40))  # Increased top padding

        #Container to hold the menu buttons
        button_frame = tk.Frame(self.main_menu_frame, bg='black')
        button_frame.pack(pady=10)

        #"Start New Game" button
        start_btn = self.create_button(button_frame, "Start New Game", self.start_game, 200)
        start_btn.pack(pady=(0, 20))  # Bottom padding between buttons

        #"Exit Game" button
        exit_btn = self.create_button(button_frame, "Exit Game", self.quit, 200)
        exit_btn.pack(pady=(0, 10))

        #Legend for food and obstacles
        legend_frame = tk.Frame(self.main_menu_frame, bg='black')
        legend_frame.pack(pady=(20, 30))

        #First row
        row1 = tk.Frame(legend_frame, bg='black')
        row1.pack()
        self.add_legend_item(row1, "red", "+1 head")
        self.add_legend_item(row1, "deepskyblue", "faster")
        #Second row
        row2 = tk.Frame(legend_frame, bg='black')
        row2.pack(pady=5)
        self.add_legend_item(row2, "lightpink", "+2 head")
        self.add_legend_item(row2, "mediumpurple", "slower")
        #Third row (gray center)
        row3 = tk.Frame(legend_frame, bg='black')
        row3.pack(pady=5)
        self.add_legend_item(row3, "gray", "obstacle")

    #Helper function to add a colored legend item
    def add_legend_item(self, parent, color, text):
        item = tk.Frame(parent, bg='black')
        item.pack(side='left', padx=20)

        #Colored square for visual
        tk.Canvas(item, width=20, height=20, bg=color, highlightthickness=0).pack(side='left')
        #Text description next to the square
        tk.Label(item, text=f" {text}", fg='white', bg='black', font=("Courier", 12)).pack(side='left')

    #Create green button
    def create_button(self, parent, text, command, width):
        btn_canvas = tk.Canvas(parent, width=width, height=50, bg='black', highlightthickness=0)
        btn_canvas.pack_propagate(False)

        #Draw rounded corner rectangle
        radius = 25

        btn_canvas.create_oval(0, 0, radius * 2, 50, fill='limegreen', outline='limegreen')
        btn_canvas.create_oval(width - radius * 2, 0, width, 50, fill='limegreen', outline='limegreen')
        btn_canvas.create_rectangle(radius, 0, width - radius, 50, fill='limegreen', outline='limegreen')

        #Centered button text
        btn_canvas.create_text(width // 2, 25, text=text, fill='white', font=("Courier", 16))

        # Click handler
        def on_click(event):
            command()

        btn_canvas.bind("<Button-1>", on_click)
        return btn_canvas

    #Creates lower bar (timer)
    def create_lower_bar(self):
        self.bottom_frame = tk.Frame(self, bg='black')
        self.bottom_frame.pack(fill="x", side="bottom", pady=(0, 10))

        self.bottom_bar = tk.Canvas(self.bottom_frame, width=900, height=30, bg="black", highlightthickness=0)
        self.bottom_bar.pack()

        self.time_text = self.bottom_bar.create_text(450, 15, text="Time: 0s", fill="white", font=("Courier", 16))
        self.start_time = None
        self.elapsed_time = 0

    def show_frame(self, frame):
        #Hide all frames (menu, game, game over, win screen)
        for f in (self.main_menu_frame, self.game_frame, self.game_over_frame, self.win_frame):
            f.pack_forget() #Remove from display
        frame.pack(expand=True, fill='both')  #Show the selected frame

        #Display the timer (not in main menu)
        if frame in [self.game_frame, self.game_over_frame, self.win_frame]:
            self.bottom_frame.pack(fill="x", side="bottom", pady=(0, 10))
            self.update_timer()
        else:
            self.bottom_frame.pack_forget()

    def start_game(self):
        #Unbind previous key bindings to avoid duplicates
        self.unbind_all("<Left>")
        self.unbind_all("<Right>")
        self.unbind_all("<Up>")
        self.unbind_all("<Down>")

        #Reset game settings
        self.level = 1
        self.score = 0
        self.snake = [(100, 100), (80, 100), (60, 100)] #Start position
        self.snake_direction = 'Right'
        self.speed = 100
        self.obstacles = []
        self.food = None
        self.food_type = None

        #Timer
        self.start_time = time.time()
        self.elapsed_time = 0 #Reset the time to 0
        self.game_running = True
        self.update_timer() #Update timer display continuously
        self.last_speed_update_time = 0

        #Remove old canvas if game is restarted
        if hasattr(self, 'canvas'):
            self.canvas.destroy()

        #Create a new canvas for drawing the game
        self.canvas = tk.Canvas(self.game_frame, width=860, height=600, bg='black')
        self.canvas.pack(expand=True)

        #Bind arrow keys to snake movement
        self.bind_all("<Left>", self.change_direction)
        self.bind_all("<Right>", self.change_direction)
        self.bind_all("<Up>", self.change_direction)
        self.bind_all("<Down>", self.change_direction)

        #Start the game frame
        self.load_level()
        self.show_frame(self.game_frame)
        self.run_game()

    #Load the level (board size, obstacles, etc.)
    def load_level(self):
        #Set maximum canvas size to fit within window size
        canvas_max_w = 860
        canvas_max_h = 600

        #Randomly choose a width and height within limit size
        self.width = min(random.choice([w for w in range(500, canvas_max_w + 1, 50)]), canvas_max_w)
        self.height = min(random.choice([h for h in range(300, canvas_max_h + 1, 50)]), canvas_max_h)

        #Increase speed as level increases
        self.speed = max(40, 130 - self.level * 15)

        #Apply new canvas size
        self.canvas.config(width=self.width, height=self.height)

        #Reset snake position at the center of the board
        length = len(self.snake)
        start_x = (self.width // 2) // self.cell_size * self.cell_size
        start_y = (self.height // 2) // self.cell_size * self.cell_size

        #Rebuild snake body in the opposite direction of movement
        self.snake = []
        for i in range(length):
            if self.snake_direction == 'Right':
                segment = (start_x - i * self.cell_size, start_y)
            elif self.snake_direction == 'Left':
                segment = (start_x + i * self.cell_size, start_y)
            elif self.snake_direction == 'Down':
                segment = (start_x, start_y - i * self.cell_size)
            elif self.snake_direction == 'Up':
                segment = (start_x, start_y + i * self.cell_size)
            self.snake.append(segment)

        #Define the safe zone and obstacles
        safe_zone = self.get_safe_zone()
        obstacle_count = min(5 + self.level * 2, 25)
        self.obstacles = self.generate_obstacles(obstacle_count, safe_zone)

        #Spawn food and update UI
        self.spawn_food()
        self.update_ui()

    #Update timer on the bottom bar
    def update_timer(self):
        if not self.game_running:
            return
        self.elapsed_time = int(time.time() - self.start_time)
        self.bottom_bar.itemconfig(self.time_text, text=f"Time: {self.elapsed_time}s")

        #Increase speed every 10 seconds
        if self.elapsed_time % 10 == 0 and self.elapsed_time != self.last_speed_update_time:
            self.speed = max(self.min_speed, self.speed - 5)
            self.last_speed_update_time = self.elapsed_time

        self.after(1000, self.update_timer)

    #Define the safe zone to avoid spawning obstacles too close to the snake
    def get_safe_zone(self):
        buffer_cells = 3  #Number of cells around the snake to keep clear
        start_x, start_y = self.snake[0]  #Snake head position
        safe_zone = []

        #Add surrounding cells in a square area to the safe zone
        for dx in range(-buffer_cells, buffer_cells + 1):
            for dy in range(-buffer_cells, buffer_cells + 1):
                x = start_x + dx * self.cell_size
                y = start_y + dy * self.cell_size
                safe_zone.append((x, y))

        #Add one cell ahead in current direction
        if self.snake_direction == 'Left':
            safe_zone.append((start_x - self.cell_size, start_y))
        elif self.snake_direction == 'Right':
            safe_zone.append((start_x + self.cell_size, start_y))
        elif self.snake_direction == 'Up':
            safe_zone.append((start_x, start_y - self.cell_size))
        elif self.snake_direction == 'Down':
            safe_zone.append((start_x, start_y + self.cell_size))

        return safe_zone

    #Update the game interface (clear and redraw the snake, food, score, and obstacles)
    def update_ui(self):
        #Clear game area and top bar
        self.canvas.delete('all')
        self.top_bar.delete('all')

        #Display snake length, level, and score on the top bar
        self.top_bar.create_text(20, 20, anchor='w', text=f"🟩🟩🟩 {len(self.snake)}", fill='white', font=("Courier", 16))
        self.top_bar.create_text(450, 20, text=f"LEVEL {self.level}", fill='white', font=("Courier", 16))
        self.top_bar.create_text(880, 20, anchor='e', text=f"score : {self.score}", fill='white', font=("Courier", 16))

        #Draw each segment of the snake
        for x, y in self.snake:
            self.canvas.create_rectangle(x, y, x + self.cell_size, y + self.cell_size, fill='limegreen')

        #Draw the food if it exists (color depending on its type)
        if self.food:
            color = {1: 'red', 2: 'lightpink', 3: 'deepskyblue', 4: 'mediumpurple'}.get(self.food_type, 'red')
            self.canvas.create_rectangle(self.food[0], self.food[1],
                                         self.food[0] + self.cell_size, self.food[1] + self.cell_size,
                                         fill=color)
        #Draw obstacle
        for ox, oy in self.obstacles:
            self.canvas.create_rectangle(ox, oy, ox + self.cell_size, oy + self.cell_size, fill='gray')

    #Generate obstacles randomly on the board
    #Make sure: avoiding the snake, food, and safe zone
    def generate_obstacles(self, count, safe_zone):
        obstacles = []
        spawn_y = self.snake[0][1]
        #Block the entire row to avoid spawning directly in front of snake
        blocked_row = [(x * self.cell_size, spawn_y) for x in range(self.width // self.cell_size)]
        blocked_positions = set(safe_zone + blocked_row)
        attempts = 0
        max_attempts = count * 10  #Prevent infinite loop

        #Try to place obstacles until reaching the desired count or exceed attempts
        while len(obstacles) < count and attempts < max_attempts:
            x = random.randint(0, (self.width - self.cell_size) // self.cell_size) * self.cell_size
            y = random.randint(0, (self.height - self.cell_size) // self.cell_size) * self.cell_size

            if ((x, y) not in self.snake and
                    (x, y) != self.food and
                    (x, y) not in blocked_positions and
                    (x, y) not in obstacles):
                obstacles.append((x, y))

            attempts += 1

        return obstacles

    #Spawn food at a random empty location and assign it a type
    def spawn_food(self):
        while True:
            x = random.randint(0, (self.width - self.cell_size) // self.cell_size) * self.cell_size
            y = random.randint(0, (self.height - self.cell_size) // self.cell_size) * self.cell_size
            if (x, y) not in self.snake and (x, y) not in self.obstacles:
                self.food = (x, y)
                self.food_type = random.choice([1, 2, 3, 4])
                break

    #Main game loop that runs repeatedly at intervals based on current speed
    def run_game(self):
        if not self.game_running:
            return

        #Win condition: if snake length reaches 8
        if len(self.snake) >= 8:
            self.game_running = False
            self.handle_win()
            return

        self.move_snake()

        #Continue running if no game over condition occurred
        if not self.check_game_over():
            self.after(self.speed, self.run_game)

    #Moves the snake
    #Based on: current direction, checks for food, grows snake, and updates game state
    def move_snake(self):
        head_x, head_y = self.snake[0]

        #Move the head one cell in current direction
        if self.snake_direction == 'Left':
            head_x -= self.cell_size
        elif self.snake_direction == 'Right':
            head_x += self.cell_size
        elif self.snake_direction == 'Up':
            head_y -= self.cell_size
        elif self.snake_direction == 'Down':
            head_y += self.cell_size

        new_head = (head_x, head_y)

        #Check if food is eaten
        if new_head == self.food:
            self.score += 10 #Increase score

            growth = 0
            #Check food type and apply effect
            if self.food_type == 1:  #Red: +1 length
                growth = 1
            elif self.food_type == 2:  #Pink: +2 length
                growth = 2
            elif self.food_type == 3:  #Blue: speed up
                self.speed = max(30, self.speed - 10)
            elif self.food_type == 4:  #Purple: slow down
                self.speed += 10

            #Grow the snake accordingly
            if growth > 0:
                self.snake = [new_head] + self.snake #Add new head
                for _ in range(growth - 1):
                    self.snake.append(self.snake[-1]) #Add more tail
            else:
                self.snake = [new_head] + self.snake[:-1] #Just continue move

            #Level up every 20 points
            if self.score % 20 == 0:
                self.level += 1
                self.load_level()
                return  #Exit early since level is changing

            self.spawn_food() #Generate new food
        else:
            #Normal move (no food): update snake position
            self.snake = [new_head] + self.snake[:-1]

        self.update_ui() #Redraw screen

    #Handles arrow key events to change direction
    def change_direction(self, event):
        opposite = {'Left': 'Right', 'Right': 'Left', 'Up': 'Down', 'Down': 'Up'}
        new_direction = event.keysym
        if new_direction in ['Left', 'Right', 'Up', 'Down']:
            #Prevent 180° reversal
            if new_direction != opposite.get(self.snake_direction):
                self.snake_direction = new_direction

    #Called when player wins (snake reaches max length)
    def handle_win(self):
        self.show_frame(self.win_frame)

    #Checks for game over conditions
    #by hitting wall, self, or obstacles
    def check_game_over(self):
        head = self.snake[0]
        x, y = head

        #Hit wall
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            self.game_running = False
            self.reason_label.config(text="You hit the wall!")
            self.show_frame(self.game_over_frame)
            return True

        #Hit itself
        if head in self.snake[1:]:
            self.game_running = False
            self.reason_label.config(text="You hit yourself!")
            self.show_frame(self.game_over_frame)
            return True

        #Hit obstacle
        if head in self.obstacles:
            self.game_running = False
            self.reason_label.config(text="You hit an obstacle!")
            self.show_frame(self.game_over_frame)
            return True

        return False

    #Creates Game Over Display
    def create_game_over_screen(self):
        self.game_over_frame.configure(bg='black') #Black background for Game Over

        #Game Over main title (large font, bold)
        game_over_font = font.Font(family="Comic Sans MS", size=48, weight="bold")
        game_over_label = tk.Label(self.game_over_frame, text="GAME OVER", fg='limegreen', bg='black',
                                   font=game_over_font)
        game_over_label.pack(pady=(100, 10))

        #Label to show reason for game over (3 conditions)
        reason_font = font.Font(family="Comic Sans MS", size=24, slant="italic")
        self.reason_label = tk.Label(self.game_over_frame, text="", fg='white', bg='black', font=reason_font)
        self.reason_label.pack(pady=(0, 40))

        #Frame to hold the buttons
        button_frame = tk.Frame(self.game_over_frame, bg='black')
        button_frame.pack()

        #Restart button
        start_btn = self.create_button(button_frame, "Restart", self.start_game, 180)
        start_btn.pack(side='left', padx=20)

        #Exit button
        exit_btn = self.create_button(button_frame, "Exit Game", self.quit, 180)
        exit_btn.pack(side='left', padx=20)

    #Display a message in the center of the canvas
    def game_over(self, msg):
        self.canvas.create_text(self.width // 2, self.height // 2,
                                text=msg, fill='white', font=("Courier", 24))

    #Create winning screen
    def create_win_screen(self):
        self.win_frame.configure(bg='black')

        #"YOU WIN" Title (large, bold, gold text)
        win_font = font.Font(family="Comic Sans MS", size=48, weight="bold")
        win_label = tk.Label(self.win_frame, text="YOU WIN!", fg='gold', bg='black', font=win_font)
        win_label.pack(pady=(100, 10))

        #Congratulation subtext
        congrats_font = font.Font(family="Comic Sans MS", size=24, slant="italic")
        congrats_label = tk.Label(self.win_frame, text="Congratulations!", fg='white', bg='black',
                                  font=congrats_font)
        congrats_label.pack(pady=(0, 40))

        #Frame for buttons
        button_frame = tk.Frame(self.win_frame, bg='black')
        button_frame.pack()

        #Restart button
        restart_btn = self.create_button(button_frame, "Restart", self.start_game, 180)
        restart_btn.pack(side='left', padx=20)

        #Exit button
        exit_btn = self.create_button(button_frame, "Exit Game", self.quit, 180)
        exit_btn.pack(side='left', padx=20)

#Start the game only if this file is run directly
if __name__ == "__main__":
    game = SnakeGame() #Create an instance of the SnakeGame class
    game.mainloop() #Start the Tkinter main event loop