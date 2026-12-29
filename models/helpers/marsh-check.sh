cd $HOME/Sites/ten-thousand-starlings/models; L=~/idle8/tts-work/bs-lead
{ sed "s/NSNAME/marshx/" lib/kit.inc; cat marsh/a_pier.inc marsh/b_land.inc marsh/c_wild.inc marsh/z_index.inc lib/tail.inc; } > $L/src/examples/flagship/marshx.blood
cd $L; .toolchain/blood-0.0.23-f3fc22cb0/bin/blood check --all-errors bloodshot.marshx.main > target/check.log 2>&1; date >> target/check.log
