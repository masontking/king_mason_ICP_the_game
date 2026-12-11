
# import everything needed
import pygame as pg
from pygame.sprite import Sprite
from settings import *
from utils import *

from random import randint
from os import path
from math import floor

vec = pg.math.Vector2

unit_stats = [{"name": "Spear", "melee": 12, "range": 2, "cost": 0, "influence": 0},
              {"name": "Iron Sword & Bow", "melee": 8, "range": 8, "cost": 4, "influence": 12},
              {"name": "Old Musket & Lance", "melee": 10, "range": 15, "cost": 8, "influence": 18},
              {"name": "Improved Musket with Bayonet", "melee": 10, "range": 25, "cost": 15, "influence": 30},
              {"name": "Cavalry", "melee": 28, "range": 0, "cost": 10, "influence": 36},
              {"name": "Catapult", "melee": 0, "range": 22, "cost": 9, "influence": 18},
              {"name": "Cannons", "melee": 0, "range": 36, "cost": 14, "influence": 48}]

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
def clicked_on_sprite(sprite, length):
    if length == 'short':
        # checks the position of the mouse and if it's clicked down
        if pg.mouse.get_just_pressed()[0] and sprite.rect.x < pg.mouse.get_pos()[0] and sprite.rect.x + sprite.dimensions.x * sprite.scale > pg.mouse.get_pos()[0] and sprite.rect.y < pg.mouse.get_pos()[1] and sprite.rect.y + sprite.dimensions.y * sprite.scale > pg.mouse.get_pos()[1]:
            return True
        else:
            return False
    elif length == 'long':
        if pg.mouse.get_pressed()[0] and sprite.rect.x < pg.mouse.get_pos()[0] and sprite.rect.x + sprite.dimensions.x * sprite.scale > pg.mouse.get_pos()[0] and sprite.rect.y < pg.mouse.get_pos()[1] and sprite.rect.y + sprite.dimensions.y * sprite.scale > pg.mouse.get_pos()[1]:
            return True
        else:
            return False

# deletes all of the sprites in a group
def kill_all(group):
    for i in group.sprites(): # pygame documentation also helped with this
        i.kill()

# this is the gold mine of my code. basic_initiation runs all the usual __init__ steps so I never have
# to type the same 10 lines of code over again. written all by me with no help whatsoever.
def basic_initiation(sprite, game, x, y, color, spritesheet, sheet_x, sheet_y, sheet_w, sheet_h, colorkey, groups, scale):
    sprite.groups = groups
    Sprite.__init__(sprite, sprite.groups)
    sprite.game = game
    if color:
        sprite.image = pg.Surface((sheet_w, sheet_h))
        sprite.image.fill(color)
    elif spritesheet:
        sprite.spritesheet = Spritesheet(path.join(game.img_dir, spritesheet))
        sprite.image = sprite.spritesheet.get_image(sheet_x, sheet_y, sheet_w, sheet_h)
        sprite.image = pg.transform.scale(sprite.image, (sheet_w*scale, sheet_h*scale))
    sprite.scale = scale
    sprite.rect = sprite.image.get_rect()
    sprite.rect.x = x
    sprite.rect.y = y
    sprite.dimensions = vec(sheet_w, sheet_h)
    if colorkey:
        sprite.image.set_colorkey(colorkey)

class Player(Sprite):
    def __init__(self, game, x, y):
        basic_initiation(self, game, x, y, False, 'spritesheet_brit.png', TILESIZE, 0, TILESIZE, TILESIZE, GRAY, (game.all_sprites, game.players), 1)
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
        

        self.animate()    
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls,'x','player')
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls,'y','player')
        self.rect.center = self.hit_rect.center
# This sprite is for controlling the menu popup that shows when you collide with the barracks building.
class Barracks_Menu(Sprite):
    def __init__(self, game, part):
        self.part = part # there are 2 parts: one is the background of the menu, the other is the red x at the top right corner.
        if part == 0:
            basic_initiation(self, game, 80, 80, GRAY, False, 0, 0, (WIDTH - 160), (HEIGHT - 160), False, (game.all_sprites, game.all_barracksmenu), 1)
            card_amount = 0
            tile_amount = 0
            for i in range(7):
                if i in self.game.units:
                    Unit_Card(self.game, 100 + card_amount * 144, 180, 2, (game.all_sprites, game.all_barracksmenu), i, True)
                    card_amount += 1
                if i in self.game.inventory:
                    Weapon_Tile(self.game, 100 + tile_amount * 72, 505, 2, (game.all_sprites, game.all_barracksmenu), i, ['show text'])
                    tile_amount += 1
        if part == 1:
            basic_initiation(self, game, WIDTH - (80 + TILESIZE), 80, False, 'spritesheet_brit.png', TILESIZE*7, TILESIZE*4, TILESIZE, TILESIZE, False, (game.all_sprites, game.all_barracksmenu), 1)
    def update(self):
        if self.part == 0:
            self.game.text_queue += [["BARRACKS", 50, WHITE, 210, 90]]
            self.game.text_queue += [["Units:", 30, WHITE, 130, 140]]
            self.game.text_queue += [["Weapons in Inventory:", 30, WHITE, 220, 470]]
        if self.part == 1:
            if clicked_on_sprite(self, 'short'):
                kill_all(self.game.all_barracksmenu)
class Armory_Menu(Sprite):
    def __init__(self, game, part):
        self.part = part # there are 4 parts: one is the background of the menu, one is the red x at the top right corner,
        # one is the sprite with the countries, and one is the counter of how much money you have.
        if part == 0:
            basic_initiation(self, game, 80, 80, GRAY, False, 0, 0, (WIDTH - 160), (HEIGHT - 160), False, (game.all_sprites, game.all_armorymenu), 1)
        elif part == 1:
            basic_initiation(self, game, WIDTH - (80 + TILESIZE), 80, False, 'spritesheet_brit.png', TILESIZE*7, TILESIZE*4, TILESIZE, TILESIZE, False, (game.all_sprites, game.all_armorymenu), 1)
        elif part == 2:
            basic_initiation(self, game, 100, 180, False, 'spritesheet_brit.png', 0, TILESIZE*5, TILESIZE*4, TILESIZE, BLACK, (game.all_sprites, game.all_armorymenu), 4)
            for i in range(4):
                count = 0
                for j in range(7):
                    if j in self.game.country_market[i]['shop']:
                        Weapon_Tile(self.game, 100+i*TILESIZE*4, 320+count*TILESIZE*2, 2, (game.all_sprites, game.all_armorymenu), j, ['show cost', i, 'buy on click'])
                        count += 1
        elif part == 3:
            basic_initiation(self, game, 400, 90, False, 'spritesheet_brit.png', TILESIZE*5, TILESIZE*5, TILESIZE, TILESIZE, BLACK, (game.all_sprites, game.all_armorymenu), 2)
            for i in range(len(str(game.coins))):
                Num(game, 456+44*i, 90, (TILESIZE*2)/9, (game.all_sprites, game.all_armorymenu), int(str(game.coins)[i]))
    def update(self):
        if self.part == 0:
            self.game.text_queue += [["ARMORY:", 50, WHITE, 190, 90]]
            self.game.text_queue += [["Weapons in Markets:", 30, WHITE, 210, 140]]
        if self.part == 1:
            if clicked_on_sprite(self, 'short'):
                kill_all(self.game.all_armorymenu)
class Industry_Menu(Sprite):
    def __init__(self, game, part, parent_sprite):
        self.part = part
        self.parent_sprite = parent_sprite
        if part == 0:
            basic_initiation(self, game, 80, 80, GRAY, False, 0, 0, (WIDTH - 160), (HEIGHT - 160), False, (game.all_sprites, game.all_industrymenu), 1)
        elif part == 1:
            basic_initiation(self, game, WIDTH - (80 + TILESIZE), 80, False, 'spritesheet_brit.png', TILESIZE*7, TILESIZE*4, TILESIZE, TILESIZE, False, (game.all_sprites, game.all_industrymenu), 1)
        elif part == 2:
            basic_initiation(self, game, 400, 90, False, 'spritesheet_brit.png', TILESIZE*5, TILESIZE*5, TILESIZE, TILESIZE, BLACK, (game.all_sprites, game.all_industrymenu), 2)
            for i in range(len(str(parent_sprite.profit))):
                Num(game, 456+44*i, 90, (TILESIZE*2)/9, (game.all_sprites, game.all_industrymenu), int(str(parent_sprite.profit)[i]))
        elif part == 3:
            basic_initiation(self, game, 90, 350, False, 'spritesheet_brit.png', TILESIZE*6, TILESIZE*5, TILESIZE*2, TILESIZE, False, (game.all_sprites, game.all_industrymenu), 3)
    def update(self):
        if self.part == 0:
            self.game.text_queue += [["INDUSTRY:", 50, WHITE, 200, 90]]
        if self.part == 1:
            if clicked_on_sprite(self, 'short'):
                kill_all(self.game.all_industrymenu)
        if self.part == 3:
            if clicked_on_sprite(self, 'short'):
                self.game.coins += self.parent_sprite.profit
                self.parent_sprite.profit = 0
                kill_all(self.game.all_industrymenu)
                for i in range(4):
                    Industry_Menu(self.game, i, self.parent_sprite)
class Battle_Menu(Sprite):
    def __init__(self, game, part, stats):
        self.part = part
        if part == 0:
            basic_initiation(self, game, 80, 80, GRAY, False, 0, 0, (WIDTH - 160), (HEIGHT - 160), False, (game.all_sprites, game.all_battlemenu), 1)
            card_y = 0
            card_x = 0
            for i in range(7):
                if i in stats['player units']:
                    Unit_Card(game, 100 + card_x*TILESIZE*4, 150 + card_y * TILESIZE*6, 2, (game.all_sprites, game.all_battlemenu), i, False)
                    card_x += 1
                    if card_x == 6:
                        card_y += 1
                        card_x = 0
        elif part == 1:
            basic_initiation(self, game, WIDTH - (80 + TILESIZE), 80, False, 'spritesheet_brit.png', TILESIZE*7, TILESIZE*4, TILESIZE, TILESIZE, False, (game.all_sprites, game.all_battlemenu), 1)
    def update(self):
        if self.part == 0:
            self.game.text_queue += [["BATTLE:", 50, WHITE, 200, 90]]
        if self.part == 1:
            if clicked_on_sprite(self, 'short'):
                kill_all(self.game.all_battlemenu)
# the unit card sprite will be used for multiple things, hence why I added so much variability in the code. Unit cards
# show which units are in which places, like hanging out in the barracks or fighting against the British in a battle.
class Unit_Card(Sprite):
    def __init__(self, game, x, y, scale, groups, unit_id, upgrading_possible):
        self.unit_id = unit_id
        self.upgrading_possible = upgrading_possible
        basic_initiation(self, game, x, y, False, 'unit_cards.png', unit_id * (TILESIZE*2), 0, TILESIZE*2, TILESIZE*3, False, groups, scale)
        # this jumble of colors is to do all of the calculations for how many units there are and how much melee and ranged
        # damage they do. It will then make number sprites on the screen representing those values.
        for i in range(len(str(unit_stats[self.unit_id]["melee"] * self.game.units.count(self.unit_id)))):
            Num(self.game, (x + 43*scale + i*6*scale), (y + 73*scale), scale, groups, int(str(unit_stats[self.unit_id]["melee"] * self.game.units.count(self.unit_id))[i]))
        for i in range(len(str(unit_stats[self.unit_id]["range"] * self.game.units.count(self.unit_id)))):
            Num(self.game, (x + 43*scale + i*6*scale), (y + 83*scale), scale, groups, int(str(unit_stats[self.unit_id]["range"] * self.game.units.count(self.unit_id))[i]))
        for i in range(len(str(self.game.units.count(self.unit_id)))):
            Num(self.game, (x + 48*scale + i*6*scale), (y + 63*scale), scale, groups, int(str(self.game.units.count(self.unit_id))[i]))
        if upgrading_possible:
            Upgrade_Button(self.game, x, y + 194, 2, groups, unit_id)
    def update(self):
        if self.upgrading_possible:
            self.game.text_queue += [[unit_stats[self.unit_id]["name"], 15, WHITE, self.rect.x+(TILESIZE*2)*(self.scale/2), self.rect.y+(TILESIZE*3)*self.scale+TILESIZE*self.scale]]
class Weapon_Tile(Sprite):
    def __init__(self, game, x, y, scale, groups, weapon_id, modifiers):
        self.modifiers = modifiers
        self.weapon_id = weapon_id
        if 'upgrade click' in modifiers:
            if modifiers[1]['upgradeable']:
                basic_initiation(self, game, x, y, False, 'spritesheet_brit.png', weapon_id*TILESIZE, TILESIZE*4, TILESIZE, TILESIZE, False, groups, scale)
            else:
                basic_initiation(self, game, x, y, False, 'spritesheet_brit.png', weapon_id*TILESIZE, TILESIZE*6, TILESIZE, TILESIZE, False, groups, scale)
        else:
            basic_initiation(self, game, x, y, False, 'spritesheet_brit.png', weapon_id*TILESIZE, TILESIZE*4, TILESIZE, TILESIZE, False, groups, scale)
        if 'show cost' in self.modifiers:
            Weapon_Cost_Sprite(self.game, x+TILESIZE*scale, y, scale, groups, weapon_id, self.modifiers[self.modifiers.index('show cost')+1])
    def update(self):
        if 'show text' in self.modifiers:
            self.game.text_queue += [[str(self.game.inventory.count(self.weapon_id)) + "x", 15*self.scale, WHITE, self.rect.x + 16 * self.scale, self.rect.y + TILESIZE * self.scale]]
        if 'upgrade click' in self.modifiers and self.modifiers[1]['upgradeable']:
            if clicked_on_sprite(self, 'short'):
                kill_all(self.game.all_upgmenu)
                while self.modifiers[1]['unit id'] in self.game.units and self.weapon_id in self.game.inventory:
                    self.game.units[self.game.units.index(self.modifiers[1]['unit id'])] = self.weapon_id
                    self.game.inventory.pop(self.game.inventory.index(self.weapon_id))
                    self.game.inventory.append(self.modifiers[1]['unit id'])
                kill_all(self.game.all_barracksmenu)
                for i in range(2):
                    Barracks_Menu(self.game, i)
        if 'buy on click' in self.modifiers and clicked_on_sprite(self, 'short') and self.game.coins >= unit_stats[self.weapon_id]['cost']:
            self.game.country_market[self.modifiers[self.modifiers.index('buy on click')-1]]['influence'] += unit_stats[self.weapon_id]['influence']
            self.game.inventory.append(self.weapon_id)
            self.game.country_market[self.modifiers[self.modifiers.index('buy on click')-1]]['shop'].pop(self.game.country_market[self.modifiers[self.modifiers.index('buy on click')-1]]['shop'].index(self.weapon_id))
            self.game.coins -= unit_stats[self.weapon_id]['cost']
            kill_all(self.game.all_armorymenu)
            for i in range(4):
                Armory_Menu(self.game, i)
class Weapon_Cost_Sprite(Sprite):
    def __init__(self, game, x, y, scale, groups, weapon_id, country):
        basic_initiation(self, game, x, y, False, 'spritesheet_brit.png', TILESIZE*4, TILESIZE*5, TILESIZE, TILESIZE, BLACK, groups, scale)
        for i in range(len(str(unit_stats[weapon_id]['cost']))):
            Num(game, x+19+6*scale*i, y+4, scale, groups, int(str(unit_stats[weapon_id]['cost'])[i]))
        for i in range(len(str(game.country_market[country]['shop'].count(weapon_id)))):
            Num(game, x+18*scale+6*scale*i, y+15*scale, scale, groups, int(str(game.country_market[country]['shop'].count(weapon_id))[i]))
class Upgrade_Button(Sprite):
    def __init__(self, game, x, y, scale, groups, unit_id):
        self.unit_id = unit_id
        self.run = False
        for i in range(7):
            if i in game.inventory and i > unit_id:
                self.run = True
        if self.run:
            basic_initiation(self, game, x, y, False, 'spritesheet_brit.png', 0, TILESIZE*3, TILESIZE*2, TILESIZE, False, groups, scale)
        else:
            basic_initiation(self, game, x, y, False, 'spritesheet_brit.png', TILESIZE*2, TILESIZE*3, TILESIZE*2, TILESIZE, False, groups, scale)
    def update(self):
        if self.run:
            unit_row = 999
            unit_col = 999
            if clicked_on_sprite(self, 'long'):
                Upgrade_Menu(self.game, self.rect.x, self.rect.y-TILESIZE*5)
                for row, tiles in enumerate(self.game.upgrade_tree.data):
                    if str(self.unit_id) in tiles:
                        unit_row = row
                        unit_col = tiles.index(str(self.unit_id))
                    for col, tile in enumerate(tiles):
                        if tile != '-':
                            Weapon_Tile(self.game, (self.rect.x+6)+38*col, (self.rect.y-(TILESIZE*5)+6)+38*row, 1, (self.groups, self.game.all_upgmenu), int(tile), ['upgrade click', {'unit id': self.unit_id, 'upgradeable': ((int(tile) in self.game.inventory) and (row == unit_row or (col == unit_col and row > unit_row)) and not int(tile) == self.unit_id)}])
            elif pg.mouse.get_just_pressed()[0] and not clicked_on_sprite(self, 'short'):
                kill_all(self.game.all_upgmenu)
class Upgrade_Menu(Sprite):
    def __init__(self, game, x, y):
        basic_initiation(self, game, x, y, BLACK, False, 0, 0, TILESIZE*4, TILESIZE*5, False, (game.all_sprites, game.all_upgmenu, game.all_barracksmenu), 1)

class Num(Sprite):
    def __init__(self, game, x, y, scale, groups, num):
        basic_initiation(self, game, x, y, False, 'digital_numbers.png', num*5, 0, 5, 9, WHITE, groups, scale)
class Wall(Sprite):
    def __init__(self, game, x, y, color):
        basic_initiation(self, game, x*TILESIZE, y*TILESIZE, color, 'spritesheet_brit.png', 0, TILESIZE, TILESIZE, TILESIZE, BLACK, (game.all_sprites, game.all_walls), 1)
class Battle(Sprite):
    def __init__(self, game, x, y):
        basic_initiation(self, game, x, y, False, 'spritesheet_brit.png', 0, TILESIZE*2, TILESIZE, TILESIZE, GRAY, game.all_sprites, 1)
        self.player_units = game.units
    def update(self):
        if clicked_on_sprite(self, 'short'):
            for i in range(2):
                Battle_Menu(self.game, i, {'player units': self.player_units, 'british units': []})
class New_Unit(Sprite):
    def __init__(self, game, x, y):
        basic_initiation(self, game, x*TILESIZE, y*TILESIZE, False, 'spritesheet_brit.png', TILESIZE*7, TILESIZE*6, TILESIZE, TILESIZE, BLACK, (game.all_sprites), 1)
    def update(self):
        if pg.sprite.spritecollide(self, self.game.players, False):
            self.kill()
            self.game.new_units-=1
            self.game.units.append(0)
            self.game.inventory.pop(self.game.inventory.index(0))
class Influence_Bars(Sprite):
    def __init__(self, game, part, x, y, country):
        self.part = part
        self.country = country
        if part == 0:
            basic_initiation(self, game, 8, HEIGHT-78*2, False, 'xp_bars.png', 0, 0, 35, 74, BLACK, (game.all_sprites), 2)
            for i in range(4):
                Influence_Bars(game, 1, 10 + i*16, HEIGHT-30, i)
        elif part == 1:
            basic_initiation(self, game, x, y, game.country_market[country]['color'], False, 0, 0, 12, 20, False, (game.all_sprites), 1)
    def update(self):
        if self.part == 1:
            self.set_bar()
    def set_bar(self):
        self.image = pg.Surface((12, self.game.country_market[self.country]['influence']))
        self.image.fill(self.game.country_market[self.country]['color'])
        self.rect.y = HEIGHT-30-self.game.country_market[self.country]['influence']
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
        basic_initiation(self, game, x*TILESIZE, y*TILESIZE, color, False, 0, 0, TILESIZE, TILESIZE, False, game.all_sprites, 1)

class Building(Sprite):
    def __init__(self, game, x, y, sheet_x, sheet_y, building):
        basic_initiation(self, game, x*TILESIZE, y*TILESIZE, False, 'spritesheet_brit.png', sheet_x, sheet_y, TILESIZE*2, TILESIZE*2, BLACK, (game.all_sprites, game.all_buildings, eval('game.all_' + building)), 1)
        self.building = building
        self.player_collided = True
        if building == 'industries':
            self.method = randint(0,1)
            self.cooldown = Cooldown()
            self.cooldown.event_time = floor(pg.time.get_ticks()/1000)
            self.profit = 0
    def update(self):
        if self.building == 'industries':
            self.cooldown.ticking()
            if self.cooldown.delta > 9:
                self.cooldown.event_time = floor(pg.time.get_ticks()/1000)
                self.profit += 5
        if pg.sprite.spritecollide(self, self.game.players, False):
            if self.player_collided:
                self.player_collided = False # makes it so when the player collides with the building, you only open 1 menu.
                if self.building == 'barracks':
                    for i in range(2):
                        Barracks_Menu(self.game, i)
                elif self.building == 'armories':
                    for i in range(4):
                        Armory_Menu(self.game, i)
                elif self.building == 'industries':
                    for i in range(4):
                        Industry_Menu(self.game, i, self)
        else:
            self.player_collided = True