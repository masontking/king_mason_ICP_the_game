
# import everything needed
import pygame as pg
from pygame.sprite import Sprite
from settings import *
from utils import *

from random import randint
from os import path
from math import floor

vec = pg.math.Vector2

unit_stats = [{"name": "Spear", "melee": 12, "range": 2},
              {"name": "Iron Sword & Bow", "melee": 8, "range": 8},
              {"name": "Old Musket & Lance", "melee": 10, "range": 15},
              {"name": "Improved Musket with Bayonet", "melee": 10, "range": 25},
              {"name": "Cavalry", "melee": 25, "range": 0},
              {"name": "Catapult", "melee": 0, "range": 22},
              {"name": "Cannons", "melee": 0, "range": 36}]

def collide_hit_rect(one, two):
    return one.hit_rect.colliderect(two.rect) # checks if colliderects are touching each other

# if we collide with walls, this function runs.
def collide_with_walls(sprite, group, dir, collidingObj):
    if dir == "x":
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            # checks to see if collision is from the left
            if hits[0].rect.centerx > sprite.hit_rect.centerx:
                sprite.pos.x = hits[0].rect.left - sprite.hit_rect.width / 2
            # checks for collision from the right
            if hits[0].rect.centerx < sprite.hit_rect.centerx:
                sprite.pos.x = hits[0].rect.right + sprite.hit_rect.width / 2
            if collidingObj == 'player':
                sprite.vel.x = 0
            elif collidingObj == 'mob':
                sprite.vel.x *= -1
                print('y collide')
            sprite.hit_rect.centerx = sprite.pos.x
    if dir == "y":
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            # checks to see if collision is from the top
            if hits[0].rect.centery > sprite.hit_rect.centery:
                sprite.pos.y = hits[0].rect.top - sprite.hit_rect.height / 2
            # checks for collision from the bottom
            if hits[0].rect.centery < sprite.hit_rect.centery:
                sprite.pos.y = hits[0].rect.bottom + sprite.hit_rect.height / 2
            if collidingObj == 'player':
                sprite.vel.y = 0
            elif collidingObj == 'mob':
                sprite.vel.y *= -1
                print('x collide')
            sprite.hit_rect.centery = sprite.pos.y
# checks if you've clicked on an object, returns true if so. Credit to the pygame documentation fot the pg.mouse.get_pos(), it helped a lot developing this function!
def clicked_on_sprite(x, y, w, h):
    if pg.mouse.get_pressed()[0] and x < pg.mouse.get_pos()[0] and x + w > pg.mouse.get_pos()[0] and y < pg.mouse.get_pos()[1] and y + h > pg.mouse.get_pos()[1]:
        return True
    else:
        return False

# deletes all of the sprites in a group
def kill_all(group):
    for i in group.sprites(): # pygame documentation also helped with this
        i.kill()

# this is the gold mine of my code. basic_initiation runs all the usual __init__ steps so I never have
# to type the same 10 lines of code over again. written all by me with no help whatsoever.
def basic_initiation(sprite, game, x, y, color, spritesheet, sheet_x, sheet_y, sheet_w, sheet_h, colorkey, groups):
    sprite.groups = groups
    Sprite.__init__(sprite, sprite.groups)
    sprite.game = game
    if color:
        sprite.image = pg.Surface((sheet_w, sheet_h))
        sprite.image.fill(color)
    elif spritesheet:
        sprite.spritesheet = Spritesheet(path.join(game.img_dir, spritesheet))
        sprite.image = sprite.spritesheet.get_image(sheet_x, sheet_y, sheet_w, sheet_h)
    sprite.rect = sprite.image.get_rect()
    sprite.rect.x = x
    sprite.rect.y = y
    if colorkey:
        sprite.image.set_colorkey(colorkey)

class Player(Sprite):
    def __init__(self, game, x, y):
        basic_initiation(self, game, x, y, False, 'spritesheet_brit.png', TILESIZE, 0, TILESIZE, TILESIZE, GRAY, game.all_sprites)
        self.load_images()
        self.hit_rect = PLAYER_HIT_RECT # initialize hit rect
        self.vel = vec(0,0)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        self.last_update = 0
        self.current_frame = 0
        self.building_collided = False
    def get_keys(self):
        # get events based on keys
        # change velocity baesd on keys
        keys = pg.key.get_pressed()
        if keys[pg.K_LEFT] or keys[pg.K_a]: # if a or left arrow is pressed, the player moves left.
            self.vel.x = -PLAYER_SPEED
        elif keys[pg.K_RIGHT] or keys[pg.K_d]: # if d or right arrow is pressed, the player moves right.
            self.vel.x = PLAYER_SPEED
        elif keys[pg.K_UP] or keys[pg.K_w]: # if w or up arrow is pressed, the player moves up.
            self.vel.y = -PLAYER_SPEED
        elif keys[pg.K_DOWN] or keys[pg.K_s]: # if s or down arrow is pressed, the player moves down.
            self.vel.y = PLAYER_SPEED
        
    def animate(self):
        # use the time element to get now
        now = pg.time.get_ticks()
        if now - self.last_update > 200:
            self.last_update = now
            bottom = self.rect.bottom
            if self.vel.x != 0 or self.vel.y != 0:
                self.current_frame = (self.current_frame + 1) % len(self.walking_frames) # go to the next frame
                self.image = self.walking_frames[self.current_frame]
                # these determine where to rotate the player based on which direction you're headed.
                if self.vel.x > 0:
                    self.image = pg.transform.rotate(self.image, 270)
                if self.vel.x < 0:
                    self.image = pg.transform.rotate(self.image, 90)
                if self.vel.y > 0:
                    self.image = pg.transform.rotate(self.image, 180)
            else:
                self.image = self.idle_frame
            self.rect = self.image.get_rect()
            self.image.set_colorkey(GRAY)
            self.rect.bottom = bottom
    def load_images(self): # load in the frames
        self.idle_frame = self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE)
        self.walking_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE),
                               self.spritesheet.get_image(TILESIZE,0,TILESIZE, TILESIZE),
                               self.spritesheet.get_image(TILESIZE*2,0,TILESIZE, TILESIZE),
                               self.spritesheet.get_image(TILESIZE*3,0,TILESIZE, TILESIZE)
                               ]
    def update(self):
        self.vel = vec(0,0)
        self.get_keys()
        self.rect.center = self.pos
        self.pos += self.vel * self.game.dt
        hits = pg.sprite.spritecollide(self, self.game.all_coins, True)
        if hits:
            for i in range(10):
                Particle(self.game, hits[0].pos.x, hits[0].pos.y)
            self.coins += 1
            self.game.coin_snd.play()
        if pg.sprite.spritecollide(self, self.game.all_buildings, False):
            if self.building_collided:
                self.building_collided = False # makes it so when you collide with the building, you only open 1 menu.
                print('collided w building')
                for i in range(2):
                    Barracks_Menu(self.game, i)
        else:
            self.building_collided = True
        self.animate()    
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls,'x','player')
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls,'y','player')
        self.rect.center = self.hit_rect.center
# This sprite is for controlling the menu popup that shows when you collide with the barracks building.
class Barracks_Menu(Sprite):
    def __init__(self, game, part):
        self.part = part
        if part == 0:
            basic_initiation(self, game, 80, 80, GRAY, False, 0, 0, (WIDTH - 160), (HEIGHT - 160), False, (game.all_sprites, game.all_barracksmenu))
            card_amount = 0
            for i in range(7):
                if i in self.game.units:
                    Unit_Card(self.game, 100 + card_amount * 144, 180, 2, (game.all_sprites, game.all_barracksmenu), i)
                    card_amount += 1
                    Barracks_Menu
        if part == 1:
            basic_initiation(self, game, WIDTH - (80 + TILESIZE), 80, False, 'spritesheet_brit.png', 0, TILESIZE*3, TILESIZE, TILESIZE, False, (game.all_sprites, game.all_barracksmenu))
    def update(self):
        if self.part == 0:
            self.game.text_queue += [["BARRACKS", 50, WHITE, 210, 90]]
            self.game.text_queue += [["Units:", 30, WHITE, 130, 140]]
            self.game.text_queue += [["Weapons in Inventory:", 30, WHITE, WIDTH/2, 420]]
            inventory_place = 450
            for i in range(7):
                if i in self.game.inventory:
                    self.game.text_queue += [[unit_stats[i]["name"] + " " + str(self.game.inventory.count(i)) + "x", 30, WHITE, WIDTH/2, inventory_place]]
                    inventory_place += 30
        if self.part == 1:
            if clicked_on_sprite(self.rect.x, self.rect.y, TILESIZE,TILESIZE):
                kill_all(self.game.all_barracksmenu)
class Unit_Card(Sprite):
    def __init__(self, game, x, y, scale, groups, unit_id):
        self.scale = scale
        self.unit_id = unit_id
        basic_initiation(self, game, x, y, False, 'unit_cards.png', unit_id * (TILESIZE*2), 0, TILESIZE*2, TILESIZE*3, False, groups)
        self.image = pg.transform.scale(self.image, (TILESIZE*2*scale, TILESIZE*3*scale))
        for i in range(0,len(str(unit_stats[self.unit_id]["melee"] * self.game.units.count(self.unit_id)))):
            Num(self.game, (x + 43*scale + i*6*scale), (y + 73*scale), scale, groups, int(str(unit_stats[self.unit_id]["melee"] * self.game.units.count(self.unit_id))[i]))
        for i in range(0,len(str(unit_stats[self.unit_id]["range"] * self.game.units.count(self.unit_id)))):
            Num(self.game, (x + 43*scale + i*6*scale), (y + 83*scale), scale, groups, int(str(unit_stats[self.unit_id]["range"] * self.game.units.count(self.unit_id))[i]))
        for i in range(0,len(str(self.game.units.count(self.unit_id)))):
            Num(self.game, (x + 48*scale + i*6*scale), (y + 63*scale), scale, groups, int(str(self.game.units.count(self.unit_id))[i]))
    def update(self):
        self.game.text_queue += [[unit_stats[self.unit_id]["name"], 15, WHITE, self.rect.x+(TILESIZE*2)*(self.scale/2), self.rect.y+(TILESIZE*3)*self.scale]]

class Num(Sprite):
    def __init__(self, game, x, y, scale, groups, num):
        basic_initiation(self, game, x, y, False, 'digital_numbers.png', num*5, 0, 5, 9, WHITE, groups)
        self.image = pg.transform.scale(self.image, (5*scale, 9*scale))
class Wall(Sprite):
    def __init__(self, game, x, y, color):
        basic_initiation(self, game, x*TILESIZE, y*TILESIZE, color, 'spritesheet_brit.png', 0, TILESIZE, TILESIZE, TILESIZE, BLACK, (game.all_sprites, game.all_walls))

class Particle(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_particles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE/8,TILESIZE/8))
        self.image.fill(YELLOW)
        self.rect = self.image.get_rect()
        self.vx, self.vy = 0,0
        self.x = x
        self.y = y
        self.countdown = Cooldown()
        self.countdown.event_time = floor(pg.time.get_ticks()/1000)
        self.speedX = 2 * (randint(-20, 20)/10)
        self.speedY = 2 * (randint(-20, 20)/10)
        self.rect.x = self.x
        self.rect.y = self.y
    def update(self):
        self.countdown.ticking()
        self.rect.x += self.speedX
        self.rect.y += self.speedY
        if self.countdown.delta > 1:
            self.kill()


class Mob(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_mobs
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png")) # get the image from the spritesheet
        self.image = self.spritesheet.get_image(0,TILESIZE*2,TILESIZE,TILESIZE) # set sprite's image
        self.speed = 1
        self.rect = self.image.get_rect()
        self.hit_rect = MOB_HIT_RECT
        self.vel = vec(1,1)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        self.last_update = 0
        self.current_frame = 0
        self.load_images()
        print("initiated mob")
        print(self.rect.x)
        print(self.rect.y)
    def animate(self):
        # use the time element to get now
        now = pg.time.get_ticks()
        if now - self.last_update > 350:
            self.last_update = now
            self.current_frame = (self.current_frame + 1) % len(self.idle_frames) # go to the next frame
            bottom = self.rect.bottom
            self.image = self.idle_frames[self.current_frame]
            self.image.set_colorkey(BLACK)
            self.rect.bottom = bottom
    def load_images(self): # load in the frames
        self.idle_frames = [self.spritesheet.get_image(0,TILESIZE*2,TILESIZE, TILESIZE),
                            self.spritesheet.get_image(TILESIZE,TILESIZE*2,TILESIZE, TILESIZE)
                            ]
    
    def update(self):
        self.animate()
        self.pos += self.vel * self.game.dt * MOB_SPEED
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls,'x','mob')
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls,'y','mob')
        self.rect.center = self.hit_rect.center
class Coin(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_coins
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png")) # get the image from the spritesheet
        self.image = self.spritesheet.get_image(0,TILESIZE*3,TILESIZE,TILESIZE) # set sprite's image
        self.rect = self.image.get_rect()
        self.vx, self.vy = 0,0
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        self.last_update = 0
        self.current_frame = 0
        self.load_images()
    def animate(self):
        # use the time element to get now
        now = pg.time.get_ticks()
        if now - self.last_update > 350:
            self.last_update = now
            self.current_frame = (self.current_frame + 1) % len(self.idle_frames) # go to the next frame
            bottom = self.rect.bottom
            self.image = self.idle_frames[self.current_frame]
            self.image.set_colorkey(BLACK)
            self.rect.bottom = bottom
    def load_images(self): # load in the frames
        self.idle_frames = [self.spritesheet.get_image(0,TILESIZE*3,TILESIZE, TILESIZE),
                            self.spritesheet.get_image(TILESIZE,TILESIZE*3,TILESIZE, TILESIZE),
                            self.spritesheet.get_image(TILESIZE*2,TILESIZE*3,TILESIZE, TILESIZE),
                            self.spritesheet.get_image(TILESIZE*3,TILESIZE*3,TILESIZE, TILESIZE)
                            ]
    def update(self):
        self.animate()
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y


class BGSprite(Sprite): # this is for sprites that don't have a function. They are just there for asthetics.
    def __init__(self, game, x, y, color):
        basic_initiation(self, game, x*TILESIZE, y*TILESIZE, color, False, 0, 0, TILESIZE, TILESIZE, False, game.all_sprites)

class Building(Sprite):
    def __init__(self, game, x, y, sheet_x, sheet_y):
        basic_initiation(self, game, x*TILESIZE, y*TILESIZE, False, 'spritesheet_brit.png', sheet_x, sheet_y, TILESIZE*2, TILESIZE*2, BLACK, (game.all_sprites, game.all_buildings))