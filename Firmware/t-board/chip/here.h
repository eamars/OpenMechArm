#include "t-board.h"

#define HERE_LINES 1
#define here_start t_board_start
#define here_frame(line, frame) board_frame(frame)
#ifdef IN_MAGNET
#define here_tick(ms, senses) t_board_tick(ms, senses, reads_now(IN_PLUG), reads_now(IN_MAGNET))
#else
#define here_tick(ms, senses) t_board_tick(ms, senses, reads_now(IN_PLUG), -1)      // the board as it is drawn has no such input yet
#endif
