#include "t-board.h"

#define HERE_LINES 1
#define here_start t_board_start
#define here_frame(line, frame) board_frame(frame)
#define here_tick(ms, senses) t_board_tick(ms, senses, reads_now(IN_PLUG))
