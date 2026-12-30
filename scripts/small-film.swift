// Writes assets/video/fentes-small.mp4, the film for phones: swift scripts/small-film.swift, from the site's folder.
import AVFoundation

let input = AVURLAsset(url: URL(fileURLWithPath: "assets/video/fentes.mp4"))
let output = URL(fileURLWithPath: "assets/video/fentes-small.mp4")
try? FileManager.default.removeItem(at: output)
let track = try await input.loadTracks(withMediaType: .video)[0]
let size = try await track.load(.naturalSize)
let width = 960, height = Int((960 * size.height / size.width / 2).rounded()) * 2

let reader = try AVAssetReader(asset: input)
let frames = AVAssetReaderTrackOutput(track: track, outputSettings: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_420YpCbCr8BiPlanarVideoRange])
reader.add(frames)
let writer = try AVAssetWriter(outputURL: output, fileType: .mp4)
writer.shouldOptimizeForNetworkUse = true
let film = AVAssetWriterInput(mediaType: .video, outputSettings: [
    AVVideoCodecKey: AVVideoCodecType.h264, AVVideoWidthKey: width, AVVideoHeightKey: height,
    AVVideoCompressionPropertiesKey: [AVVideoAverageBitRateKey: 900_000, AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel],
])
writer.add(film)
reader.startReading()
writer.startWriting()
writer.startSession(atSourceTime: .zero)
while let frame = frames.copyNextSampleBuffer() {
    while !film.isReadyForMoreMediaData { usleep(2000) }
    film.append(frame)
}
film.markAsFinished()
await writer.finishWriting()
print("\(Int(size.width))x\(Int(size.height)) to \(width)x\(height)", writer.status == .completed ? "done" : "\(writer.error!)")
