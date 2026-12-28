#include "t-board.h"

#define HERE_LINES 1
#define here_start t_board_start
#define here_frame(line, frame) board_frame(frame)
#define HAS_ITS_PLUG 3000                   // mV: the input that says so lies on 3.3 V
#define here_tick(ms, senses) t_board_tick(ms, senses, reads_now(IN_PLUG), reads_now(IN_READS_A_MAGNET) > HAS_ITS_PLUG ? reads_now(IN_MAGNET) : -1, reads_amps(reads_now(IN_AMPS)))
