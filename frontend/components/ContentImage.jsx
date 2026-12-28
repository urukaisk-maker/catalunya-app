import Image from 'next/image';
import { contentImage } from '@/lib/contentImages';

export default function ContentImage({ category, name }) {
  return (
    <Image
      src={contentImage(category, name)}
      alt={`Il·lustració conceptual de ${name}`}
      width={640}
      height={360}
      className="content-image"
    />
  );
}
