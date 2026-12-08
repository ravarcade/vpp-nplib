-- The rules of a new table: a game of one to four players, run the way a
-- pinball machine runs one. A coin buys a credit. Start begins a game, and
-- pressed again while the first ball is played adds a player. Each player
-- plays BALLS_PER_GAME balls in turn; when the last player has played their
-- last ball, the game is over.
--
-- The engine keeps the books: each player's score, ball number and extra
-- balls, whose turn it is, whether a game is on. This script decides every
-- step. Change any of it — a table far from the usual flow is yours to write.
--
-- The table keeps its credits, its high scores and the last game's scores
-- between plays (`kept.ron`). After a game each player whose score takes a
-- place enters their initials on the Player's screen, one after another:
-- the flipper buttons choose a letter and Start takes it.
--
-- Every element is a global named after its id; `np types` writes the
-- declarations an editor completes against.

-- How a game is set up.
local BALLS_PER_GAME = 3
local MAX_PLAYERS = 4 -- the engine keeps books for four at most
local FREE_PLAY = true -- false: a game and each player added cost a credit
local SERVE_DELAY_MS = 500 -- the pause before a ball, as a machine takes

-- Between games the flipper buttons move nothing: the table waits for Start.
game.FlipperButtons = false

-- What the table holds as it opens.
for place, held in game.HighScores do
    log("high score " .. place .. ": " .. held.Initials .. " " .. held.Score)
end

-- A ball for the player whose turn it is, after a short pause.
local serve = Timer(SERVE_DELAY_MS)
serve.Once = true
serve.OnTimer = function()
    game:ServeBall()
end

-- A coin is a credit.
game.OnCoin = function()
    game:AddCredits(1)
end

-- Whether Start is paid for: always in free play, else by taking a credit.
local function paid()
    if FREE_PLAY then
        return true
    end
    if game.Credits == 0 then
        return false
    end
    game:AddCredits(-1)
    return true
end

-- Start begins a game, or adds a player while the first ball is played.
game.OnStart = function()
    if not game.InPlay then
        -- A ball still on the table from before waits to drain.
        if game.BallsInPlay == 0 and paid() then
            game:BeginGame()
        end
    elseif game.CurrentPlayer == 1 and game.BallNumber <= 1 and #game.Players < MAX_PLAYERS then
        if paid() then
            game:AddPlayer()
        end
    end
end

game.OnGameStart = function()
    game.FlipperButtons = true
    log("a new game")
end

game.OnPlayerAdded = function(_, player)
    log("player " .. player .. " joins")
end

-- Each turn begins with a ball: the first player's when the game begins,
-- the next player's when the turn passes.
game.OnPlayerUp = function(_, player)
    log("player " .. player .. " is up")
    serve:Start()
end

game.OnGameOver = function()
    game.FlipperButtons = false
    for player, books in game.Players do
        log("player " .. player .. " scored " .. books.Score)
        game:EnterHighScore(player)
    end
end

-- A player's entry done: the place their score took, 0 for none.
game.OnHighScoreDone = function(_, player, place)
    if place > 0 then
        log("player " .. player .. " holds high score " .. place)
    end
end

-- Points, unless the table is tilted: a tilt takes the flipper buttons away
-- until the last ball in play is gone, and scores nothing meanwhile.
local function score(points)
    if game.InPlay and not game.Tilted then
        game:AddScore(points)
    end
end

game.OnTilt = function()
    log("tilt")
end

-- A slingshot that fires scores and lights the lamp standing in it.
slingshot_left.OnFired = function()
    sling_left_lamp.Intensity = 1.0
    score(10)
end

slingshot_right.OnFired = function()
    sling_right_lamp.Intensity = 1.0
    score(10)
end

-- The ball is over: the same player shoots again if they are owed an extra
-- ball, else the turn passes — or, after the last player's last ball, the
-- game is over.
local function ball_over()
    if game.ExtraBalls > 0 then
        -- Served while the drained ball is still counted in play, so it is
        -- the same ball again and its number stays.
        game.ExtraBalls -= 1
        game:ServeBall()
    elseif game.CurrentPlayer == #game.Players and game.BallNumber >= BALLS_PER_GAME then
        game:EndGame()
    else
        game:NextPlayer()
    end
end

-- A ball drained. `BallsInPlay` still counts it here; while others are in
-- play (a multiball) the ball goes on, and the last one ends it.
game.OnDrain = function()
    sling_left_lamp.Intensity = 0.0
    sling_right_lamp.Intensity = 0.0
    if game.InPlay and game.BallsInPlay <= 1 then
        ball_over()
    end
end
