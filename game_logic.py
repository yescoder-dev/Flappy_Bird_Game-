import pygame as pg
import sys,time
from birdcode import Bird
from pipecode import Pipe



class Game:
    def __init__(self):
         # Setting Window config
        pg.init()
        self.width = 600
        self.height = 768
        
        
        self.scale_factor=1.5
        self.win=pg.display.set_mode((self.width,self.height))
        self.clock=pg.time.Clock()
        self.move_speed=250
        self.start_monitaring=False
        self.font=pg.font.Font("Assets/assets/font.ttf", 20)
        self.score_text=self.font.render("Score: 0",True,(0,0,0))
        self.score_text_rect=self.score_text.get_rect(center=(70,20))
        self.score=0
        self.high_score=self.load_high_score()
        self.high_score_text=self.font.render(f"High Score: {self.high_score} ",True,(0,0,0))
        self.high_score_text_rect=self.high_score_text.get_rect(center=(119,60))
        

        self.restart_text=self.font.render("Restart",True,(0,0,0))
        self.restart_text_rect=self.restart_text.get_rect(center=(300, 700))
        self.bird=Bird(self.scale_factor)
        
        self.is_enter_pressed=False
        self.is_game_started=True
        self.pipes=[]
        self.pipe_generat_counter=71
        self.setUpBgAndGround()
        self.score_sfx=pg.mixer.Sound("Assets/assets/sfx/score.wav") 
        self.dead_sfx=pg.mixer.Sound("Assets/assets/sfx/score.wav")
        
        

        

        self.gameloop()



    def gameloop(self): 
        last_time=time.time()
        while True:
            # calcuating delta time
            new_time=time.time()
            dt=new_time-last_time
            last_time=new_time
            for events in pg.event.get():
                if events.type == pg.QUIT:
                    self.save_high_score()    
                    pg.quit()
                    sys.exit()
                if events.type==pg.KEYDOWN and self.is_game_started:
                    if events.key==pg.K_RETURN:
                        self.is_enter_pressed=True
                        self.bird.update_on=True
                    if events.key==pg.K_SPACE and self.is_enter_pressed: 
                        self.bird.flap(dt)
                if events.type==pg.MOUSEBUTTONUP:
                    if self.restart_text_rect.collidepoint(pg.mouse.get_pos()):
                        self.save_high_score()
                        self.restartGame()
                 

            self.updatereverything(dt)
            self.checkCollision()
            self.cheakkscore()
            self.drawEverything()
            pg.display.update()  
            self.clock.tick(60)
            

    


        
    def restartGame(self):
        self.score=0
        self.score_text=self.font.render("Score : 0  ",True,(0,0,0))
        self.is_enter_pressed=False
        self.is_game_started=True
        self.bird.resetPosition()
        self.pipes.clear()
        self.pipe_generat_counter=71
        self.bird.update_on=False

    def load_high_score(self):
        try:
            with open("highscore.txt", "r") as file: 
                return int(file.read().strip())
        except:
            return 0

        
    def save_high_score(self):
        try:

            if self.score > self.high_score:
                self.high_score = self.score
                with open("highscore.txt", "w") as file:
                        file.write(str(self.high_score))

                self.high_score_text = self.font.render(f"High Score : {self.high_score}", True, (0,0,0))

            
        except:
            pass


    def cheakkscore(self):
        if len(self.pipes)>0:
            if (self.bird.rect.left>self.pipes[0].rect_down.left and
            self.bird.rect.right < self.pipes[0].rect_down.right and not self.start_monitaring):
                self.start_monitaring=True
            if self.bird.rect.left > self.pipes[0].rect_down.right and self.start_monitaring:
               self.start_monitaring=False
               self.score+=1
               self.score_sfx.play()
               self.score_text=self.font.render(f"Score : {self.score}",True,(0,0,0))
               

            



    def checkCollision(self):
        if len(self.pipes):
            if self.bird.rect.bottom>568:
                self.bird.update_on=False
                self.is_enter_pressed=False
                self.is_game_started=False
            if (self.bird.rect.colliderect(self.pipes[0].rect_down) or
            self.bird.rect.colliderect(self.pipes[0].rect_up)):
                self.is_enter_pressed=False
                self.is_game_started=False
                self.dead_sfx.play()
                
            
                

    def updatereverything(self,dt):
        if self.is_enter_pressed:
            # moving the ground
            self.ground1_rect.x-=self.move_speed*dt
            self.ground2_rect.x-=self.move_speed*dt

            if self.ground1_rect.right<0:
                self.ground1_rect.x=self.ground2_rect.right
            if self.ground2_rect.right<0:
                self.ground2_rect.x=self.ground1_rect.right

            #generating pipes
            if self.pipe_generat_counter>70:
                self.pipes.append(Pipe(self.scale_factor,self.move_speed))
                self.pipe_generat_counter=0
            self.pipe_generat_counter+=1
            #moving the pipes

            for pipe in self.pipes:
                pipe.update(dt)

            if len(self.pipes)!=0:
                if self.pipes[0].rect_up.right<0:
                    self.pipes.pop(0)
                    
            #moving the bird

        self.bird.update(dt)  

  

    def drawEverything(self):
         self.win.blit(self.bg_img,(0,-240))
         for pipes in self.pipes:
             pipes.drawPipe(self.win) 
         self.win.blit(self.ground1_img,self.ground1_rect)
         self.win.blit(self.ground2_img,self.ground2_rect)
         self.win.blit(self.bird.image,self.bird.rect)
         self.win.blit(self.score_text,self.score_text_rect)
         self.win.blit(self.high_score_text,self.high_score_text_rect)
         if not self.is_game_started:
             self.win.blit(self.restart_text,self.restart_text_rect)

    def setUpBgAndGround(self):
        # Loading images for bg and ground
        self.bg_img=pg.transform.scale_by(pg.image.load("Assets/assets/bg.png").convert(),self.scale_factor)
        self.ground1_img=pg.transform.scale_by(pg.image.load("Assets/assets/ground.png").convert(),self.scale_factor)
        self.ground2_img=pg.transform.scale_by(pg.image.load("Assets/assets/ground.png").convert(),self.scale_factor)
        
        self.ground1_rect=self.ground1_img.get_rect()
        self.ground2_rect=self.ground2_img.get_rect()
        
        self.ground1_rect.x = 0
        self.ground2_rect.x = self.ground1_rect.right
        self.ground1_rect.y=568
        self.ground2_rect.y=568
                
if __name__ == "__main__":
    game=Game()