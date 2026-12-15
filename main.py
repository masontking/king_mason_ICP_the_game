
# this file was created by MASON KING
# code inspired by Chris Bradfield who was inspired by Notch

# import everything needed to run the code
import pygame as pg
from os import path
from settings import *
from sprites import *
from utils import *
from random import choice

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
        self.text_queue = []
        self.path_list = []
        self.units = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]
        self.inventory = [1,1,1,1,1]
        self.odds_queue = [2,5,2,5,4,4,3,3,4,6,4,6,3,3,6,4,3,6,4,3,3]
        self.odd_addition_cooldown = Cooldown()
        self.odd_addition_cooldown.event_time = floor(pg.time.get_ticks()/1000)
        self.current_odds = [1,1]
        self.country_market = [{'name': 'France', 'shop': [1,1,2 ], 'cooldown': 10, 'influence': 0, 'color': (0,0,255), 'inf limit': 124}, {'name': 'Spain', 'shop': [1,1], 'cooldown': 14, 'influence': 0, 'color': (255,255,0), 'inf limit': 106}, {'name': 'Netherlands', 'shop': [1], 'cooldown': 25, 'influence': 0, 'color': (255,128,0),'inf limit': 50}, {'name': 'Portugal', 'shop': [1], 'cooldown': 26, 'influence': 0, 'color': (0,128,0), 'inf limit': 46}]
        self.coins = 50
        self.new_units = 0
        self.new_unit = Cooldown()
        self.influence_limit = Cooldown()
        self.new_unit.event_time = floor(pg.time.get_ticks()/1000)
        self.influence_limit.event_time = floor(pg.time.get_ticks()/1000)
        self.battle_cooldown = Cooldown()
        self.battle_cooldown.event_time = floor(pg.time.get_ticks()/1000)
        self.battle_cooldown_wait = 1
        self.markets_cooldown = [Cooldown(),Cooldown(),Cooldown(),Cooldown()]
        self.colonized = False
        for i in range(len(self.markets_cooldown)):
            self.markets_cooldown[i].event_time = floor(pg.time.get_ticks()/1000)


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
        self.draw_text("FPS: " + str(floor(1/self.dt)), 24, WHITE, WIDTH-50, 0)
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
        self.odd_addition_cooldown.ticking()
        self.battle_cooldown.ticking()
        self.new_unit.ticking()
        self.influence_limit.ticking()
        if self.odd_addition_cooldown.delta > 40:
            self.current_odds.append(self.odds_queue[0])
            self.odds_queue.pop(0)
            self.odd_addition_cooldown.event_time = floor(pg.time.get_ticks()/1000)
        if self.battle_cooldown.delta > self.battle_cooldown_wait:
            Battle(self, 32, 32)
            self.battle_cooldown_wait = 1000
        if self.new_unit.delta > 10 and self.inventory.count(0) > self.new_units:
            rand_tile = choice(self.path_list)
            New_Unit(self, rand_tile[0], rand_tile[1])
            self.new_unit.event_time = floor(pg.time.get_ticks()/1000)
            self.new_units += 1
        if self.influence_limit.delta > 23:
            self.influence_limit.event_time = floor(pg.time.get_ticks()/1000)
            if self.country_market[0]['influence'] >= 5:
                self.country_market[0]['influence'] -= 5
            if self.country_market[1]['influence'] >= 4:
                self.country_market[1]['influence'] -= 4
            if self.country_market[2]['influence'] >= 2:
                self.country_market[2]['influence'] -= 2
            if self.country_market[3]['influence'] >= 2:
                self.country_market[3]['influence'] -= 2

        for i in range(len(self.markets_cooldown)):
            self.markets_cooldown[i].ticking()
            if self.markets_cooldown[i].delta > self.country_market[i]['cooldown']:
                self.markets_cooldown[i].event_time = floor(pg.time.get_ticks()/1000)
                self.country_market[i]['shop'].append(choice(self.current_odds))
        for i in range(4):
            if self.country_market[i]['influence'] >= self.country_market[i]['inf limit']:
                self.colonized = True
                self.colonized_reason = 'i' + str(i)
    def end_screen(self):
        self.screen.fill(BLACK)
        self.draw_text("GAME OVER", 100, RED, WIDTH/2, 100)
        if self.colonized_reason[0] == 'i':
            self.draw_text("You had too much influence from " + self.country_market[int(self.colonized_reason[1])]['name'], 50, WHITE, WIDTH/2, 220)
        pg.display.flip()

# run the game :D
if __name__ == "__main__":
    g = Game()
while g.running:
    g.new()
    g.run()