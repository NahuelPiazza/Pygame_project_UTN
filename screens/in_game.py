import pygame as pg
import sys

from Utils import constants


# < ------------------------ variables y constantes ------------------------ >

screen = pg.display.set_mode((constants.DISPLAY_WIDTH, constants.DISPLAY_HEIGTH))
background_game = pg.transform.scale(pg.image.load(constants.BACKGROUND_GAME_PATH).convert(),(constants.DISPLAY_WIDTH,constants.DISPLAY_HEIGTH))
spaceship_sprite = pg.transform.scale(pg.image.load(constants.PLAYER_SPRITE_PATH).convert_alpha(), (150, 50))
ball_sprite = pg.transform.scale(pg.image.load(constants.BALL_SPRITE_PATH).convert_alpha(), (20, 20))
normal_brick = pg.transform.scale(pg.image.load(constants.NORMAL_BRICK_PATH).convert_alpha(), (70, 30))


def game(gral_text_font,intro_text_font ):
    lives = 3
    score = 0
    game_over_screen = False
    win_screen = False
    game_running = True
    paused = False

    #  ------------------- ladrillos -------------------

    brick_width, brick_height = normal_brick.get_size()
    brick_space = 5
    brick_rows = 6
    brick_columns = 13

    bricks = []
    start_x = (constants.DISPLAY_WIDTH // 2) - (brick_columns * (brick_width + brick_space)) // 2
    for fila in range(brick_rows):
        for col in range(brick_columns):
            brick_x = start_x + col * (brick_width + brick_space)
            brick_y = 50 + fila * (brick_height + brick_space)
            bricks.append(normal_brick.get_rect(topleft=(brick_x, brick_y)))

    bricks.clear()

    # ------------------- posicionar pelota y nave al iniciar el juego -------------------

    # pelota
    BALL_RATIO = 10
    ball_x = constants.DISPLAY_WIDTH // 2
    ball_y = constants.DISPLAY_HEIGTH // 2 + 300
    ball_rect = pg.Rect(ball_x - BALL_RATIO, ball_y - BALL_RATIO, 
                              BALL_RATIO * 2, BALL_RATIO * 2)
    ball_rect.x = constants.DISPLAY_WIDTH // 2 - BALL_RATIO
    ball_rect.y = constants.DISPLAY_HEIGTH // 2 - BALL_RATIO
    ball_dx = 4
    ball_dy = -4

    # nave
    character_sprite_rect = spaceship_sprite.get_rect(center=(constants.DISPLAY_WIDTH // 2,constants.DISPLAY_HEIGTH // 2 + 320))
    

    # ------------------- reconstruir ladrillos si es necesario -------------------
    
    if len(bricks) == 0:
        start_x = (constants.DISPLAY_WIDTH // 2) - (brick_columns * (brick_width + brick_space)) // 2
        for fila in range(brick_rows):
            for col in range(brick_columns):
                brick_x = start_x + col * (brick_width + brick_space)
                brick_y = 50 + fila * (brick_height + brick_space)
                bricks.append(normal_brick.get_rect(topleft=(brick_x, brick_y)))

    
    while game_running:

        # limitar a 60 fps
        pg.time.Clock().tick(60)
        
        # Limitar la nave a los bordes de la pantalla
        character_sprite_rect.x = max(0, character_sprite_rect.x)
        character_sprite_rect.x = min(constants.DISPLAY_WIDTH - character_sprite_rect.width, character_sprite_rect.x)

        # ------------------- sonidos -------------------
        impact_sound = pg.mixer.Sound(constants.IMPACT_SOUND_PATH)
        impact_sound.set_volume(0.4)

        fall_sound = pg.mixer.Sound(constants.FALL_SOUND_PATH)
        fall_sound.set_volume(0.6)

        # ------------------- Movimiento de la Pelota -------------------
        if not paused:
            ball_rect.x += ball_dx
            ball_rect.y += ball_dy
            
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                sys.exit()
        
                
            elif event.type == pg.KEYDOWN:
                if event.key == pg.K_p:
                    paused = not paused  # Alternar entre pausado y no pausado

        keys = pg.key.get_pressed()

        if not paused:

            if keys[pg.K_LEFT]:
                character_sprite_rect.x = max(0, character_sprite_rect.x)
                character_sprite_rect.x = min(constants.DISPLAY_WIDTH - character_sprite_rect.width, character_sprite_rect.x)
                character_sprite_rect.x -= 7
            if keys[pg.K_RIGHT]:
                character_sprite_rect.x = max(0, character_sprite_rect.x)
                character_sprite_rect.x = min(constants.DISPLAY_WIDTH - character_sprite_rect.width, character_sprite_rect.x)
                character_sprite_rect.x += 7

        if not paused:
        #  ------------------- Lógica de Colisiones -------------------
            # -------- Colisión Izquierda
            if ball_rect.left <= 0:
                impact_sound.play()
                ball_dx = abs(ball_dx) # Fuerza el rebote hacia la derecha
                ball_rect.left = 0       # Corrige la posición

            # ------------ Colisión Derecha
            elif ball_rect.right >= constants.DISPLAY_WIDTH:
                impact_sound.play()
                ball_dx = -abs(ball_dx) # Fuerza el rebote hacia la izquierda
                ball_rect.right = constants.DISPLAY_WIDTH # Corrige la posición

            # ------------------ Colisión Superior
            if ball_rect.top <= 0:
                impact_sound.play()
                ball_dy = abs(ball_dy) # Fuerza el rebote hacia abajo
                ball_rect.top = 0      # Corrige la posición

            # --------- Colisión Pelota con la Nave 
            if ball_rect.colliderect(character_sprite_rect) and ball_dy > 0:
                # Solo rebota si la pelota baja
                impact_sound.play()
                ball_dy *= -1 
                ball_rect.bottom = character_sprite_rect.top # Asegura que no se trabe
                
                # Lógica de rebote angular (convertido a entero)
                diferencia = ball_rect.centerx - character_sprite_rect.centerx
                ball_dx = int(diferencia * 0.15) 
                
                # Aseguramos una velocidad mínima en X para que no se mueva verticalmente (evita estancamiento)
                if abs(ball_dx) < 1:
                    if diferencia > 0:
                        ball_dx = 1  
                    else:
                        ball_dx = -1 


        #  ------------------- Colisión Pelota con Ladrillos -------------------

        delete_bricks = []
        for brick in bricks:
            if ball_rect.colliderect(brick):
                impact_sound.play()
                # Invertimos la dirección vertical y eliminamos el ladrillo
                ball_dy *= -1
                
                # Ajustamos posición para evitar doble rebote
                ball_rect.top = brick.bottom if ball_dy > 0 else brick.top - ball_rect.height

                delete_bricks.append(brick)
                break # un ladrillo a la vez

       
        # Eliminar los ladrillos golpeados
        for brick in delete_bricks:
            bricks.remove(brick)
            score += 10
            
        # < -------------------  Condiciones de Fin de Juego  ------------------- > 
        
        # Si la pelota cae por debajo de la nave 3 veces (Game Over)
        if ball_rect.bottom >= constants.DISPLAY_HEIGTH:
            fall_sound.play()
            lives -= 1

            if lives <= 0:
                game_over_screen = True
                win_screen = False
                game_running = False
                return (game_over_screen, win_screen, score)
            

            # vuelve a la posicion inicial
            ball_rect.x = constants.DISPLAY_WIDTH // 2 - BALL_RATIO
            ball_rect.y = constants.DISPLAY_HEIGTH // 2 - BALL_RATIO
            ball_dx = 5
            ball_dy = -5
            character_sprite_rect.center = (constants.DISPLAY_WIDTH // 2,constants.DISPLAY_HEIGTH // 2 + 320)

        
        if not bricks:
            win_screen = True
            game_over_screen = False
            game_running = False
            return (game_over_screen, win_screen, score)
           

        # < ---------------- Dibuja todo (Renderizado) ------------------------- >

        screen.blit(background_game, (0, 0))

        # Dibujar Ladrillos
        for brick in bricks:
            screen.blit(normal_brick, brick)
            

        # Dibujar Nave 
        screen.blit(spaceship_sprite, character_sprite_rect)


        # Dibujar Pelota 
        screen.blit(ball_sprite, (ball_rect.x, ball_rect.y))

        # Dibujar vidas y puntaje
        lives_text = gral_text_font.render(f"Vidas: {lives}", True, constants.WHITE)
        pause_button_text = intro_text_font.render("Pausa -> P ", True, constants.WHITE)
        score_text = gral_text_font.render(f"Puntaje: {score}", True, constants.WHITE)
        screen.blit(pause_button_text, (constants.DISPLAY_WIDTH // 2 - pause_button_text.get_width() // 2, 10))
        screen.blit(lives_text, (10, 10))   
        screen.blit(score_text, (constants.DISPLAY_WIDTH - score_text.get_width() - 10, 10))

        if paused:
            pause_text = gral_text_font.render("PAUSADO - Presiona P para continuar", True, constants.WHITE)
            pause_rect = pause_text.get_rect(center=(constants.DISPLAY_WIDTH // 2, constants.DISPLAY_HEIGTH // 2))
            screen.blit(pause_text, pause_rect)

        pg.display.flip()
