# Operators

Each picture is drawn from a test that runs the operator, so it shows what really happens. [Lesson 1](tutorial/1-first-pipeline.md#how-to-read-the-pictures) explains how to read them. The names in the box, such as `Even {}`, are small structs from `diagram_tests.blood`.

An operator with a time gives its result when the next item shows that the time has passed. Some pictures show the output at its own time instead, and say so.

## Which one do I need?

| I want to... | Use |
|---|---|
| drop repeats | [`dedup`](#dedup), or [`changes_by`](#changes_by) if several sensors share the stream |
| drop an item that was delivered twice | [`distinct`](#distinct) |
| change every item | [`scan`](#scan), or [`scan_by`](#scan_by) to remember something for each sensor |
| get one answer for everything | [`fold`](#fold) |
| get an average per minute | [`tumbling_fold`](#tumbling_fold), or [`tumbling_fold_by`](#tumbling_fold_by) for each sensor |
| get the average of the last 5 minutes, every minute | [`hopping_fold`](#hopping_fold) |
| have a value for every minute, without holes | [`resample`](#resample) |
| wait until something has settled | [`debounce`](#debounce) |
| act at once, but not too often | [`throttle`](#throttle), or [`limit`](#limit) to allow several at a time |
| notice that a sensor has stopped | [`quiet`](#quiet) or [`quiet_by`](#quiet_by) |
| compare two sensors | [`with_latest`](#with_latest) or [`combine_latest`](#combine_latest) |
| do something every second | [`every`](#every) |
| keep out times that cannot be right | [`skip_ahead`](#skip_ahead) |
| fix the order of late items | [`reorder`](#reorder) |
| try again after an error | [`recover`](#recover) |
| pass many small items between threads quickly | [`batch_within`](#batch_within), then [`flatten`](#flatten) |
| do slow work on several threads | [`parallel`](tutorial/4-threads.md#slow-work-on-several-threads) |
| pass items between threads | [the edges](#threads) |

## Where items come from

A source is any `std.Iter`, so a list or a struct of yours will do. For channels, see [Threads](#threads).

### every

Gives a tick every `period_ns` nanoseconds, and waits for it. If you ask late, one tick comes, with the number of those you missed. In the picture nobody asks between 20 and 47, so the tick of 40 also stands for that of 30. `Ticks` has the same rules without the waiting.

`every_in(unit_ns, period, clock)` does the same in your own unit: `every_in(1_000_000, 500, clock)` counts milliseconds. The clock still counts nanoseconds.

![every](img/every.svg)

## Pick, drop, change

### dedup

Drops an item that equals the one before it.

![dedup](img/dedup.svg)

### distinct

Drops an item that equals one of the last `n` it kept. In the picture the last 1 is kept again, because three others came out since.

![distinct](img/distinct.svg)

### filter

Keeps the items your `Keep` says yes to.

![filter](img/filter.svg)

### scan

Changes each item with your `Step`. The step can remember things, such as a running total. This is also `map`.

![scan](img/scan.svg)

### pairwise

Gives each item with the one before it.

![pairwise](img/pairwise.svg)

### window

Gives the last `n` items, each time a new one comes. Nothing comes out until there are `n`.

![window](img/window.svg)

### batch

Gives groups of `n` items. The last group may be smaller.

![batch](img/batch.svg)

### flatten

Gives the items of each list, one by one. The opposite of `batch`.

![flatten](img/flatten.svg)

## Start and stop

### take

Gives the first `n` items, then ends.

![take](img/take.svg)

### take_while

Ends at the first item your `Keep` says no to. `take_stopper` gives that item.

![take_while](img/take_while.svg)

### take_last

Gives the last `n` items, once the source has ended. Never returns on an endless source.

![take_last](img/take_last.svg)

### take_before

Ends at the first item that is not earlier than a time.

![take_before](img/take_before.svg)

### skip

Drops the first `n` items.

![skip](img/skip.svg)

### skip_while

Drops items until your `Keep` says no, then keeps everything.

![skip_while](img/skip_while.svg)

### skip_last

Gives everything but the last `n`.

![skip_last](img/skip_last.svg)

### skip_before

Drops items until the first one that is not earlier than a time.

![skip_before](img/skip_before.svg)

### default_if_empty

Gives a value of yours if the source had nothing.

![default_if_empty](img/default_if_empty.svg)

## Errors

### until_error

Turns `Result`s into values and ends at the first error. Ask `take_error` why it ended.

![until_error](img/until_error.svg)

### recover

After an error, goes on with the source that your `Recover` gives. For retries and fallbacks.

![recover](img/recover.svg)

## Slow down

### skip_ahead

Drops an item whose time is more than `most` ahead of a clock, and counts it. Put it first if the times come from somebody else: one item far in the future would make all that follow count as late. In the picture the clock says 20, so 35 cannot be right.

![skip_ahead](img/skip_ahead.svg)

### throttle

Keeps an item, then drops everything for a while.

![throttle](img/throttle.svg)

### limit

Keeps at most `n` items in any stretch of time, and drops the others. Short bursts pass.

![limit](img/limit.svg)

### debounce

Gives the last item of a burst, once it has been quiet for a while.

![debounce](img/debounce.svg)

### sample

Gives the last item of each period. A period with no items gives nothing.

![sample](img/sample.svg)

### resample

Gives the newest value at even times, and repeats it if nothing came.

![resample](img/resample.svg)

## Group by time

### batch_within

Gives groups of `n` items, but holds none for longer than `wait`: a group also ends when its first item is that old. Use it to send items between threads in batches. After a quiet spell, the plain form learns the time only from the next item, as in the picture. The live form does not wait for it.

![batch_within](img/batch_within.svg)

### tumbling

Groups the items of each window. A window with more than `max` comes in parts, marked `more`. The last one is marked `cut`, as the input may have ended before the window did.

![tumbling](img/tumbling.svg)

### tumbling_fold

Gives one result of your `Fold` for each window, and holds no items. `op.cut()` says whether the last one came out because the input ended.

![tumbling_fold](img/tumbling_fold.svg)

### tumbling_fold_by

Gives one result for each key and window. In the picture the tens are the sensor, and `s1=23` is the sum of sensor 1. The results of the last window are marked `cut`.

![tumbling_fold_by](img/tumbling_fold_by.svg)

### hopping_fold

Gives one result for each of many overlapping windows. Here each window is 20 long, and a new one starts every 10. `cut()` says whether the last result came out because the input ended.

![hopping_fold](img/hopping_fold.svg)

### sessions

Groups items that come close together. A gap starts a new group. The one that the end cuts short is marked `cut`.

![sessions](img/sessions.svg)

### reorder

Puts late items back in order. Waits for a while, and holds at most `max` items. `too_late()` counts those that could not be put back.

![reorder](img/reorder.svg)

## Watch

### scan_by

Like `scan`, but each key has a step of its own. The picture adds up the last digit for each sensor, which is the first digit.

![scan_by](img/scan_by.svg)

### changes_by

Keeps an item only if its value differs from the last one of the same key.

![changes_by](img/changes_by.svg)

### quiet

Reports the times in which nothing came. Drops the items.

![quiet](img/quiet.svg)

### quiet_by

The same for each key. `s1:1-?` means that sensor 1 has been silent since 1 and still is.

![quiet_by](img/quiet_by.svg)

## Join

### concat

All of the left source, then all of the right one.

![concat](img/concat.svg)

### merge

Takes turns. When one source ends, goes on with the other. `merge_all` does it for a list.

![merge](img/merge.svg)

### zip

First with first, second with second. Ends with the shorter one. `take_unpaired` gives an item that was left over.

![zip](img/zip.svg)

### merge_by_time

All items in order of time. `merge_all_by_time` does it for a list.

![merge_by_time](img/merge_by_time.svg)

### with_latest

Each item on the left, with the newest one on the right.

![with_latest](img/with_latest.svg)

### combine_latest

A new pair whenever either side has a new item.

![combine_latest](img/combine_latest.svg)

## One result

### fold

`fold(source, f)` pulls everything and gives one result of your `Fold`, or `.None` for an empty source. It never returns on an endless source.

## Threads

| | |
|---|---|
| `channel(bound)` | A channel that holds at most `bound` items. |
| `from_channel(ch)` | Reads a channel as a source. Waits for the next item. |
| `from_channel_live(ch, wait_ns, clock)` | The same, but also passes on the time when nothing comes. For the operators below. |
| `send_all(source, sink)` | Sends every item. Waits when the channel is full. |
| `send_or_discard(source, sink)` | Never waits. Drops an item that finds the channel full, and counts it. |
| `send_latest(source, ch)` | Never waits. Drops the oldest item in a full channel, and counts it. |
| `send_each(source, sinks)` | Sends every item to every channel. The slowest one sets the pace. |
| `send_by(source, sinks, route)` | Sends each item to one channel, chosen by its key. |
| `parallel(ahead)` | Runs slow work on several threads. The results keep the order of the items. |

[Lesson 4](tutorial/4-threads.md) shows them at work.

## Live forms

These work like the operator without `_live`, after `from_channel_live`. They also answer when time passes and no item comes:

`take_before_live`, `skip_before_live`, `reorder_live`, `debounce_live`, `sample_live`, `resample_live`, `batch_within_live`, `tumbling_live`, `tumbling_fold_live`, `tumbling_fold_by_live`, `hopping_fold_live`, `sessions_live`, `quiet_live`, `quiet_by_live`

## The structs you write

| Trait | You write | Used by |
|---|---|---|
| `Step<A, B>` | `step(item) -> B` | `scan`, `scan_by` |
| `Keep<T>` | `keep(item) -> bool` | `filter`, `take_while`, `skip_while` |
| `Fold<A, B>` | `add(item)`, and `finish() -> B`, which also starts afresh | `fold`, `tumbling_fold`, `tumbling_fold_by`, `hopping_fold` |
| `Route<T>` | `key(item) -> u64` | `tumbling_fold_by`, `scan_by`, `changes_by`, `quiet_by`, `send_by` |
| `Recover<E, I>` | `after(error, given) -> Option<I>` | `recover` |
| `Clock` | `now() -> u64` | `from_channel_live`, `every`, `skip_ahead` |
