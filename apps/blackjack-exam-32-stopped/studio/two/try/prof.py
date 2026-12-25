import sys; sys.path.insert(0,'/tmp/cards/two/make'); import cProfile,pstats
import v_signals as M
cProfile.run('M.scene(3)','/tmp/p'); pstats.Stats('/tmp/p').sort_stats('cumtime').print_stats(22)
