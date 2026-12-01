import os
import random # 練習2 randomのインポート（乱数使用）
import sys
import time # 演習1
import pygame as pg


WIDTH, HEIGHT = 1100, 650
#練習1 辞書DELTA作成
DELTA = {pg.K_UP : (0, -5),
        pg.K_DOWN : (0, +5),
        pg.K_LEFT : (-5, 0),
        pg.K_RIGHT : (5, 0)
        }
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(rct: pg.Rect): # 練習3 画面外判定
    """
    引数：こうかとんRectかばくだんRect（Surfaceじゃないよ）
    戻り値：タプル（横方向判定結果，縦方向判定結果）
    画面内ならTrue，画面外ならFalse
    """
    yoko, tate = True, True
    if rct.left < 0 or WIDTH < rct.right: # 横方向のはみだし判定
        yoko = False
    if rct.top < 0 or HEIGHT < rct.bottom: # 縦方向のはみだし判定
        tate = False
    return yoko,tate


def gameover(screen: pg.Surface) -> None: # 演習1 ゲームオーバー画面
    """
    引数：pg.Surface
    戻り値：なし
    5秒間ゲームオーバー画面
    """
    gg_img = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
    gg_img.fill((0, 0, 0, 180))
    fonto = pg.font.Font(None, 100) # Game Overの文字を作成
    txt = fonto.render("Game Over", True, (255, 255, 255))
    txt_rct = txt.get_rect(center=(WIDTH // 2, 300))
    
    gk_img = pg.image.load("fig/4.png").convert_alpha() # こうかとん画像を読み込む
    gk2_img = gk_img
    gk_img = pg.transform.rotozoom(gk_img, 0, 1)
    gk_rct = gk_img.get_rect(center=((WIDTH // 2) - 250, 300))
    gk2_img = pg.transform.rotozoom(gk2_img, 0, 1)
    gk2_rct = gk2_img.get_rect(center=((WIDTH // 2) + 250, 300))
    gg_img.blit(txt, txt_rct) # Surfaceに文字を描画
    gg_img.blit(gk_img, gk_rct) # Surfaceに画像を描画
    gg_img.blit(gk2_img, gk2_rct) # Surfaceに画像を描画
    screen.blit(gg_img, (0, 0)) # ゲーム画面に描画
    pg.display.update() # 画面更新
    time.sleep(5) # 5秒間表示


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]: # 演習2 爆弾の拡大加速
    """
    引数：なし
    戻り値：タプル（爆弾画像のリスト，爆弾の加速度のリスト）
    爆弾の拡大加速
    """
    bb_imgs = []
    for r in range(1, 11):
        bb_img = pg.Surface((20*r, 20*r))
        pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1, 11)]
    return bb_imgs, bb_accs


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]: # 演習3 こうかとん画像の向き切り替え
    """
    引数：なし
    戻り値：移動量のタプルをキー，こうかとん画像を値とする辞書
    こうかとんの飛ぶ向きを切り替える
    """
    kk_img = pg.image.load("fig/3.png")
    kk_img_r = pg.transform.flip(kk_img, True, False)
    kk_dict = {
        ( 0, 0): pg.transform.rotozoom(kk_img, 0, 0.9),    # キー押下がない場合（左）
        (-5, 0): pg.transform.rotozoom(kk_img, 0, 0.9),    # 左
        (-5,-5): pg.transform.rotozoom(kk_img, -45, 0.9),  # 左上
        ( 0,-5): pg.transform.rotozoom(kk_img, -90, 0.9),  # 上
        (+5,-5): pg.transform.rotozoom(kk_img_r, 45, 0.9), # 右上
        (+5, 0): pg.transform.rotozoom(kk_img_r, 0, 0.9),  # 右
        (+5,+5): pg.transform.rotozoom(kk_img_r, -45, 0.9),# 右下
        ( 0,+5): pg.transform.rotozoom(kk_img, 90, 0.9),   # 下
        (-5,+5): pg.transform.rotozoom(kk_img, 45, 0.9),   # 左下
    }
    return kk_dict


def calc_orientation(org: pg.Rect, dst: pg.Rect, current_xy: tuple[float, float]) -> tuple[float, float]: # 演習4 追従型爆弾
    """
    引数：爆弾Rect，こうかとんRect，現在の移動方向ベクトル
    戻り値：正規化された移動方向ベクトル
    追従型爆弾
    """
    x = dst.centerx - org.centerx
    y = dst.centery - org.centery
    norm = (x**2 + y**2)**0.5
    if norm < 300: #距離が300未満の時current_xyに移動させる（ゲームオーバーを防ぐ）
        return current_xy
    vx = x / norm * (50**0.5)
    vy = y / norm * (50**0.5)
    return vx, vy


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    # kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    # kk_rct = kk_img.get_rect()
    # kk_rct.center = 300, 200
    kk_imgs = get_kk_imgs() # 演習3
    kk_img = kk_imgs[(0, 0)]
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    bb_img = pg.Surface((20, 20)) # 練習2 爆弾（空のSurfaceの作成）
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10) # 練習2 爆弾（赤い円の描画）
    bb_rct = bb_img.get_rect() # 練習2 爆弾rectの取得
    bb_img.set_colorkey((0, 0, 0)) # 練習2 黒部分の透過（爆弾）
    bb_rct.centerx = random.randint(0, WIDTH) # 練習2 爆弾の初期座標x
    bb_rct.centery = random.randint(0, HEIGHT) # 練習2 爆弾の初期座標y
    vx, vy = +5, +5  # 練習2 爆弾の速度
    bb_imgs, bb_accs = init_bb_imgs() # 爆弾画像と加速度のリスト取得
    clock = pg.time.Clock()
    tmr = 0
    
    
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return
        screen.blit(bg_img, [0, 0])

        if kk_rct.colliderect(bb_rct): # 練習4 ゲームオーバー判定
            print("ゲームオーバー")
            gameover(screen) # 演習1
            return #ゲームオーバー
        screen.blit(bg_img,(0, 0))

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        # if key_lst[pg.K_UP]:
        #     sum_mv[1] -= 5
        # if key_lst[pg.K_DOWN]:
        #     sum_mv[1] += 5
        # if key_lst[pg.K_LEFT]:
        #     sum_mv[0] -= 5
        # if key_lst[pg.K_RIGHT]:
        #     sum_mv[0] += 5
        for key, mv in DELTA.items(): # 練習1 辞書DELTA使用
            if key_lst[key]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True): # 練習3 横か縦のどちらかがはみ出ていたら
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1]) # 練習3 更新前の位置に戻す

        kk_img = kk_imgs[tuple(sum_mv)]
        center = kk_rct.center
        kk_rct = kk_img.get_rect()
        kk_rct.center = center

        screen.blit(kk_img, kk_rct)

        vx, vy = calc_orientation(bb_rct, kk_rct, (vx, vy)) # 演習4 追従型爆弾
        avx = vx * bb_accs[min(tmr//500, 9)] # 演習2 爆弾の加速拡大
        avy = vy * bb_accs[min(tmr//500, 9)]
        bb_img = bb_imgs[min(tmr//500, 9)]
        center = bb_rct.center
        bb_rct.width = bb_img.get_width()
        bb_rct.height = bb_img.get_height()
        bb_rct.center = center

        bb_rct.move_ip(avx, avy)  # 爆弾の移動 
        yoko, tate = check_bound(bb_rct) #練習3
        if not yoko:  # 横方向にはみ出ていたら
            vx *= -1  # vxの符号を反転させる
        if not tate:  # 縦方向にはみ出ていたら
            vy *= -1  # vyの符号を反転させる
        
        screen.blit(bb_img, bb_rct) # 練習2 爆弾の描画
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
