
# this file was created by MASON KING
# code inspired by Chris Bradfield who was inspired by Notch

# import everything needed to run the code
import pygame as pg
from os import path
from settings import *
from sprites import *
from utils import *
from random import choice
from random import randint

class Game:
    def __init__(self):
        pg.init()   # initiate pygame
        pg.mixer.init()   # initiate audio within pygame
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        print("initiated game")
        pg.display.set_caption(TITLE) # sets the name of the window to TITLE
        self.running = True
        self.playing = True
        self.clock = pg.time.Clock()


    def load_data(self, map):
        self.game_dir = path.dirname(__file__) # game directory 
        self.game_save_file = path.join(self.game_dir, "levelnum.txt")
        self.img_dir = path.join(self.game_dir, 'images') # image directory
        # for sound handling
        self.snd_dir = path.join(self.game_dir, 'audio') # audio directory
        self.coin_snd = pg.mixer.Sound(path.join(self.snd_dir, "coin.wav"))
        self.map = Map(path.join(self.game_dir, map)) # tilemap directory
        try:
            with open(self.game_save_file, "x", encoding="utf-8") as c:
                c.write("hell yeah")
            print("file created")
        except FileExistsError:
            pass
        with open(self.game_save_file, "r") as c:
            try:
                self.level = int(c.read())
            except:
                pass
            

    def new(self):
        self.load_data('map.txt')
        self.upgrade_tree = Map(path.join(path.dirname(__file__), 'upgrade_tree.txt'))
        self.all_sprites = pg.sprite.Group() # creates a group where the sprites data will coincide
        self.players = pg.sprite.Group()
        self.all_walls = pg.sprite.Group() # creates a group where the wall sprites data will coincide
        self.all_mobs = pg.sprite.Group() # creates a group where the enemy sprites data will coincide
        self.all_coins = pg.sprite.Group() # creates a group where the coin sprites data will coincide
        self.all_particles = pg.sprite.Group() # creates a group where particle data will coincide
        self.all_buildings = pg.sprite.Group() # creates a group where building data will coincide
        self.all_barracksmenu = pg.sprite.Group() # you get the idea at this point.
        self.all_armorymenu = pg.sprite.Group()
        self.all_industrymenu = pg.sprite.Group()
        self.all_battlemenu = pg.sprite.Group()
        self.all_armories = pg.sprite.Group()
        self.all_barracks = pg.sprite.Group()
        self.all_industries = pg.sprite.Group()
        self.all_upgmenu = pg.sprite.Group()
        self.all_tutorial = pg.sprite.Group()
        self.text_queue = []
        self.path_list = []
        self.battle_space = []
        self.units = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]
        # tutorial information that is displayed
        self.tutorial = ['Welcome to the tutorial! Press WASD to move, or T to turn this off. In this \ngame, you are a Native American in the 1600s fighting against the colonizers.',
                         'Firstly, there are buildings. Walk into the buildings to see what they do!',
                         {'barracks': 'This is the BARRACKS. Here you can upgrade your army units based\non what units are in your inventrory.',
                          'industries': 'This is the INDUSTRY. Do I really need to explain it? There is\nanother one on the map as well.',
                          'armories': "This is the ARMORY. Here you can buy weapons for your army. But\ndon't buy too much from one country, or the influence bars will fill up."},
                         'Go to a different building.',
                         'A battle has appeared! Click on it to see what is going on.',
                         'Down in the bottom left corner is influence. You collect it from buying weapons.\nIf you have too much influence from a country, you lose. (press T) *end*']
        self.tutorial_up = True
        self.tutorial_passed = []
        self.tutorial_on = 0
        self.tutorial_dict = 0
        self.brits = [2,2,2,2,3,3,3,4,4,6,6]
        self.inventory = [1,1,1,1,1]
        self.odds_queue = [2,5,2,5,4,4,3,3,4,6,4,6,3,3,6,4,3,6,4,3,3]
        self.odd_addition_cooldown = Cooldown()
        self.odd_addition_cooldown.event_time = floor(pg.time.get_ticks()/1000)
        self.current_odds = [1,1]
        # this is the country market. it stores all the foreign power info.
        self.country_market = [{'name': 'France', 'shop': [1,1,2 ], 'cooldown': 10, 'influence': 0, 'color': (0,0,255), 'inf limit': 124}, {'name': 'Spain', 'shop': [1,1], 'cooldown': 14, 'influence': 0, 'color': (255,255,0), 'inf limit': 106}, {'name': 'Netherlands', 'shop': [1], 'cooldown': 25, 'influence': 0, 'color': (255,128,0),'inf limit': 50}, {'name': 'Portugal', 'shop': [1], 'cooldown': 26, 'influence': 0, 'color': (0,128,0), 'inf limit': 46}]
        self.coins = 50
        self.new_units = 0
        self.lives = 3
        self.new_unit = Cooldown()
        self.influence_limit = Cooldown()
        self.key_cooldown = Cooldown()
        self.tick1 = True
        self.new_unit.event_time = floor(pg.time.get_ticks()/1000)
        self.influence_limit.event_time = floor(pg.time.get_ticks()/1000)
        self.battle_cooldown = Cooldown()
        self.battle_cooldown.event_time = floor(pg.time.get_ticks()/1000)
        self.battle_cooldown_wait = randint(30,50)
        self.markets_cooldown = [Cooldown(),Cooldown(),Cooldown(),Cooldown()]
        self.colonized = False
        for i in range(len(self.markets_cooldown)):
            self.markets_cooldown[i].event_time = floor(pg.time.get_ticks()/1000)
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == '1':
                    Wall(self, col, row, BGCOLOR)
                if tile == '2':
                    Wall(self, col, row, False)
                if tile == '3':
                    Building(self, col, row, TILESIZE*2, TILESIZE, 'barracks')
                if tile == '4':
                    Building(self, col, row, TILESIZE*4, 0, 'armories')
                if tile == '5':
                    Building(self, col, row, TILESIZE*4, TILESIZE*2, 'industries')
                if tile == 'p':
                    self.path_list.append([col,row])
                    BGSprite(self, col, row, PATHCOLOR)
                if tile == '-':
                    self.battle_space.append([col*TILESIZE,row*TILESIZE])
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == 'C':
                    Coin(self, col, row)
                if tile == 'E':
                    self.mob = Mob(self, col, row)
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == 'P':
                    self.player = Player(self, col, row)
        Influence_Bars(self, 0, 0, 0, 0)
        Tutorial(self, self.tutorial[self.tutorial_on])
        pg.mixer.music.load(path.join(self.snd_dir, "bgmusic.mp3"))
        pg.mixer.music.play(loops=-1)
    # if the game is running, do stuff
    def run(self):
        self.playing = True
        while self.playing:
            self.dt = self.clock.tick(FPS) / 1000 # dt = delta time
            self.events()
            if not self.colonized:
                self.update()
                self.draw()
            else:
                self.end_screen()
    def events(self):
        for event in pg.event.get():
            # checks if you've closed the window or the game has quit
            if event.type == pg.QUIT:
                with open(path.join(self.game_dir, self.game_save_file), "w") as c:
                    c.write(str(self.level))
                if self.playing:
                    self.playing = False
                self.running = False

    def draw(self):
        self.screen.fill(BGCOLOR) # change the color of the background
        self.all_sprites.draw(self.screen) # puts the sprites on the screen
        self.draw_text("FPS: " + str(floor(1/self.dt)), 24, WHITE, WIDTH-50, 36)
        self.draw_text("Lives: " + str(self.lives), 24, WHITE, WIDTH-50, 0)
        self.draw_text("(lose a battle, and you lose a life. Run out of lives, and you are colonized!)", 12, WHITE, WIDTH-150, 24)
        for i in self.text_queue: # goes through a text queue created by the sprites
            self.draw_text(i[0], i[1], i[2], i[3], i[4])
        self.text_queue = []
        pg.display.flip()
    
    # draws text (pretty self explanitory)      
    def draw_text(self, text, size, color, x, y):
        font_name = pg.font.match_font('arial')
        font = pg.font.Font(font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x,y)
        self.screen.blit(text_surface, text_rect)
    
    # just update the sprites, man
    def update(self):
        self.all_sprites.update()
        # tick all the constant cooldown timers
        self.odd_addition_cooldown.ticking()
        self.battle_cooldown.ticking()
        self.new_unit.ticking()
        self.influence_limit.ticking()
        # checks the constant cooldown timers' delta
        if self.odd_addition_cooldown.delta > 40:
            self.current_odds.append(self.odds_queue[0])
            self.odds_queue.pop(0)
            self.odd_addition_cooldown.event_time = floor(pg.time.get_ticks()/1000)
        if self.battle_cooldown.delta > self.battle_cooldown_wait:
            rand_tile = choice(self.battle_space)
            Battle(self, rand_tile[0], rand_tile[1])
            self.battle_cooldown_wait = floor(pg.time.get_ticks()/1000)+randint(30,50)
            if self.tutorial_on == 4:
                self.tutorial_dict = 0
                self.update_tutorial()
        if self.new_unit.delta > 10 and self.inventory.count(0) > self.new_units:
            rand_tile = choice(self.path_list)
            New_Unit(self, rand_tile[0], rand_tile[1])
            self.new_unit.event_time = floor(pg.time.get_ticks()/1000)
            self.new_units += 1
        if self.influence_limit.delta > 23: # reduces each influence bar every 23 seconds
            self.influence_limit.event_time = floor(pg.time.get_ticks()/1000)
            if self.country_market[0]['influence'] >= 5:
                self.country_market[0]['influence'] -= 5
            if self.country_market[1]['influence'] >= 4:
                self.country_market[1]['influence'] -= 4
            if self.country_market[2]['influence'] >= 2:
                self.country_market[2]['influence'] -= 2
            if self.country_market[3]['influence'] >= 2:
                self.country_market[3]['influence'] -= 2
            if self.tutorial_on == 5:
                self.update_tutorial()

        for i in range(len(self.markets_cooldown)):
            self.markets_cooldown[i].ticking()
            if self.markets_cooldown[i].delta > self.country_market[i]['cooldown']:
                self.markets_cooldown[i].event_time = floor(pg.time.get_ticks()/1000)
                self.country_market[i]['shop'].append(choice(self.current_odds))
        # checks if any foreign influence has surpassed the threshold. if so, you lose the game.
        for i in range(4):
            if self.country_market[i]['influence'] >= self.country_market[i]['inf limit']:
                self.colonized = True
                self.colonized_reason = 'i' + str(i)
        # if you are at 0 lives, you also lose the game.
        if self.lives == 0:
            self.colonized = True
            self.colonized_reason = 'b'
        if pg.key.get_just_pressed()[pg.K_t] and self.tutorial_up:
            for i in self.all_tutorial:
                i.kill()
            self.tutorial_up = False
        if pg.sprite.groupcollide(self.players, self.all_buildings, False, False) and self.tutorial_on == 1:
            self.tutorial_on = 2
            self.kill_tutorial()
        if self.tutorial_on == 3:
            self.tutorial_on = 2
            if len(self.tutorial_passed) == 3:
                self.tutorial_on = 4
                self.kill_tutorial()
    # if update_tutorial is called, it... well... updates the tutorial.
    def update_tutorial(self):
        if self.tutorial_up:
            for i in self.all_tutorial:
                i.kill()
            if type(self.tutorial[self.tutorial_on]) == dict:
                Tutorial(self, self.tutorial[self.tutorial_on][self.tutorial_dict])
            else:
                Tutorial(self, self.tutorial[self.tutorial_on])

    def kill_tutorial(self):
        if self.tutorial_up:
            for i in self.all_tutorial:
                i.kill()
    # code that makes the end of game screen
    def end_screen(self):
        self.screen.fill(BLACK)
        self.draw_text("GAME OVER", 100, RED, WIDTH/2, 100)
        if self.colonized_reason[0] == 'i':
            self.draw_text("You had too much influence from " + self.country_market[int(self.colonized_reason[1])]['name'], 50, WHITE, WIDTH/2, 220)
        elif self.colonized_reason[0] == 'b':
            self.draw_text("You were colonized by the British because you lost all of your lives.", 40, WHITE, WIDTH/2, 220)
        if self.tick1:
            self.tick1 = False
            self.key_cooldown.event_time = floor(pg.time.get_ticks()/1000)
        self.key_cooldown.ticking()
        if self.key_cooldown.delta > 2:
            self.draw_text("Press space bar to play again!", 80, GRAY, WIDTH/2, 270)
            if pg.key.get_pressed()[pg.K_SPACE]:
                self.new()
                
        pg.display.flip()

# run the game :D
if __name__ == "__main__":
    g = Game()
while g.running:
    g.new()
    g.run()